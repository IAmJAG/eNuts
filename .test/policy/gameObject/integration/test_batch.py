# ==================================================================================
# .test/policy/gameObject/integration/test_batch.py
# ==================================================================================
# Integration tests for BCHW batch processing:
# - batch size 1 and >1
# - ordered results with frame indices
# - empty detections within a batch
# - CHW and BCHW consistency
# ==================================================================================
from __future__ import annotations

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


def _make_outputs(num_frames, detections_per_frame):
    outputs = {}
    for i in range(num_frames):
        frame_dets = []
        for j in range(detections_per_frame):
            frame_dets.append(
                makeRawDetection(
                    boxes=[[10.0 + j * 20, 10.0, 40.0 + j * 20, 40.0]],
                    scores=[0.9 - j * 0.1],
                    classIds=[j % 3],
                )
            )
        outputs[i] = frame_dets
    return outputs


def _policy(outputs, **cfg_kwargs):
    detector = FakeDetector(outputs=outputs)
    config = GameObjectRuntimeConfig(**cfg_kwargs)
    return GameObjectPolicy(detector=detector, config=config)


def test_batch_size_one():
    outputs = _make_outputs(1, 2)
    pol = _policy(outputs)
    frames = torch.rand(1, 3, 480, 640, dtype=torch.float32)
    results = pol.processBatch(frames, frameIndices=[0])
    assert len(results) == 1
    assert results[0].frameIndex == 0
    assert len(results[0].detections) == 2


def test_batch_size_greater_than_one():
    outputs = _make_outputs(4, 2)
    pol = _policy(outputs)
    frames = torch.rand(4, 3, 480, 640, dtype=torch.float32)
    results = pol.processBatch(frames, frameIndices=[10, 11, 12, 13])
    assert len(results) == 4
    assert [r.frameIndex for r in results] == [10, 11, 12, 13]
    for r in results:
        assert len(r.detections) == 2


def test_results_preserve_input_order():
    outputs = _make_outputs(3, 1)
    pol = _policy(outputs)
    frames = torch.rand(3, 3, 480, 640, dtype=torch.float32)
    results = pol.processBatch(frames, frameIndices=[5, 1, 9])
    assert [r.frameIndex for r in results] == [5, 1, 9]


def test_empty_detections_within_batch():
    # Frame 0 has detections, frame 1 has none.
    outputs = {
        0: [
            makeRawDetection(
                boxes=[[0, 0, 10, 10]], scores=[0.9], classIds=[0]
            )
        ],
        1: [],
    }
    pol = _policy(outputs)
    frames = torch.rand(2, 3, 480, 640, dtype=torch.float32)
    results = pol.processBatch(frames, frameIndices=[0, 1])
    assert len(results[0].detections) == 1
    assert results[1].detections == ()


def test_each_result_has_correct_original_dimensions():
    outputs = _make_outputs(2, 1)
    pol = _policy(outputs)
    f0 = torch.rand(3, 1080, 1920, dtype=torch.float32)
    f1 = torch.rand(3, 480, 640, dtype=torch.float32)
    frames = torch.stack([f0, f1])
    results = pol.processBatch(frames, frameIndices=[0, 1])
    assert results[0].frameWidth == 1920
    assert results[0].frameHeight == 1080
    assert results[1].frameWidth == 640
    assert results[1].frameHeight == 480


def test_chw_and_bchw_consistency_single_frame():
    # Same frame processed individually vs as batch of 1 should match.
    outputs = {
        0: [
            makeRawDetection(
                boxes=[[100.0, 50.0, 200.0, 150.0]],
                scores=[0.9],
                classIds=[0],
            )
        ]
    }
    pol = _policy(outputs)
    frame = torch.rand(3, 480, 640, dtype=torch.float32)

    r_single = pol.processFrame(frame, frameIndex=0)
    r_batch = pol.processBatch(frame.unsqueeze(0), frameIndices=[0])

    assert r_single.frameWidth == r_batch.frameWidth
    assert r_single.frameHeight == r_batch.frameHeight
    assert r_single.frameIndex == r_batch.frameIndex
    assert len(r_single.detections) == len(r_batch.detections)
    if r_single.detections and r_batch.detections:
        d1, d2 = r_single.detections[0], r_batch.detections[0]
        assert d1.boundingBox == d2.boundingBox
        assert d1.predictions == d2.predictions


def test_chw_and_bchw_consistency_multi_frame():
    outputs = _make_outputs(3, 1)
    pol = _policy(outputs)
    frames = torch.rand(3, 3, 480, 640, dtype=torch.float32)

    individual = [pol.processFrame(frames[i], frameIndex=i) for i in range(3)]
    batched = pol.processBatch(frames, frameIndices=[0, 1, 2])

    for ri, rb in zip(individual, batched):
        assert ri.frameIndex == rb.frameIndex
        assert ri.frameWidth == rb.frameWidth
        assert ri.frameHeight == rb.frameHeight
        assert len(ri.detections) == len(rb.detections)
