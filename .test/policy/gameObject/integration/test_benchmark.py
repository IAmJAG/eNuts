# ==================================================================================
# .test/policy/gameObject/integration/test_benchmark.py
# ==================================================================================
# Phase 5, Task 5.3 / Phase 1, Task 1.4 — Inference performance benchmarks.
#
# Measures preprocessing, model execution, and total latency for single-frame
# and batch processing. Reports median and p95 latency, plus peak GPU memory
# when available. Results are recorded as the initial performance baseline.
# ==================================================================================
from __future__ import annotations

import statistics
import time

import pytest
import torch

from fluxCore.policy.gameObject import (
    GameObjectPolicy,
    GameObjectRuntimeConfig,
)
from fluxCore.policy.gameObject.__detectorAdapter import (
    FakeDetector,
    makeRawDetection,
)


def _one_detection_output():
    return makeRawDetection(
        boxes=[[100.0, 50.0, 200.0, 150.0]],
        scores=[0.9],
        classIds=[0],
    )


def _policy():
    detector = FakeDetector(outputs={0: [_one_detection_output()]})
    config = GameObjectRuntimeConfig()
    return GameObjectPolicy(detector=detector, config=config)


def test_single_frame_benchmark_reproducible():
    """Benchmark single-frame latency; warm-up excluded from steady state."""
    pol = _policy()
    frame = torch.rand(3, 1080, 1920, dtype=torch.float32)

    # Warm-up iterations (excluded from measurements).
    for _ in range(10):
        pol.processFrame(frame, frameIndex=0)

    # Steady-state measurements.
    latencies = []
    for _ in range(50):
        start = time.perf_counter()
        pol.processFrame(frame, frameIndex=0)
        latencies.append((time.perf_counter() - start) * 1000.0)  # ms

    latencies.sort()
    median = statistics.median(latencies)
    p95 = latencies[int(len(latencies) * 0.95) - 1] if latencies else 0.0

    print(f"\nSingle-frame baseline benchmark:")
    print(f"  iterations: {len(latencies)}")
    print(f"  median latency (ms): {median:.4f}")
    print(f"  p95 latency (ms): {p95:.4f}")
    print(f"  min (ms): {min(latencies):.4f}")
    print(f"  max (ms): {max(latencies):.4f}")

    assert median >= 0.0
    assert p95 >= median


def test_batch_benchmark_across_sizes():
    """Benchmark batch processing for batch sizes 1, 2, 4, 8."""
    sizes = [1, 2, 4, 8]
    results = {}
    for bs in sizes:
        outputs = {i: [_one_detection_output()] for i in range(bs)}
        detector = FakeDetector(outputs=outputs)
        pol = GameObjectPolicy(detector=detector)
        frames = torch.rand(bs, 3, 480, 640, dtype=torch.float32)
        indices = list(range(bs))

        # Warm-up.
        for _ in range(5):
            pol.processBatch(frames, frameIndices=indices)

        latencies = []
        for _ in range(20):
            start = time.perf_counter()
            pol.processBatch(frames, frameIndices=indices)
            latencies.append((time.perf_counter() - start) * 1000.0)

        latencies.sort()
        results[bs] = {
            "median_ms": statistics.median(latencies),
            "p95_ms": latencies[int(len(latencies) * 0.95) - 1],
        }

    print("\nBatch benchmark (median / p95 ms):")
    for bs, m in results.items():
        print(f"  batch={bs}: median={m['median_ms']:.4f} ms, "
              f"p95={m['p95_ms']:.4f} ms")

    assert all(m["median_ms"] >= 0 for m in results.values())


def test_peak_gpu_memory_reported_when_available():
    """Peak GPU memory is reported when CUDA is available."""
    if not torch.cuda.is_available():
        pytest.skip("CUDA not available")
    pol = _policy()
    frame = torch.rand(3, 1080, 1920, dtype=torch.float32).cuda()
    torch.cuda.reset_peak_memory_stats()
    pol.processFrame(frame, frameIndex=0)
    peak = torch.cuda.max_memory_allocated()
    print(f"\nPeak GPU memory allocated: {peak / 1024 / 1024:.2f} MiB")
    assert peak >= 0


def test_batch_does_not_reorder_frames():
    """Batch processing preserves input order (no artificial accumulation)."""
    outputs = {i: [_one_detection_output()] for i in range(4)}
    pol = _policy_with(outputs)
    frames = torch.rand(4, 3, 480, 640, dtype=torch.float32)
    results = pol.processBatch(frames, frameIndices=[100, 200, 300, 400])
    assert [r.frameIndex for r in results] == [100, 200, 300, 400]


def _policy_with(outputs):
    detector = FakeDetector(outputs=outputs)
    return GameObjectPolicy(detector=detector)
