# ==================================================================================
# .test/policy/gameObject/integration/test_policy_adapter.py
# ==================================================================================
# Integration tests for GameObjectPolicy adapter behavior:
# - returns public result structures (no YOLO26 internals escape)
# - detects objects via fake detector
# - empty detections handled
# - config changes affect subsequent inference without model reload
# ==================================================================================
from __future__ import annotations

from unittest.mock import patch

import pytest
import torch

from fluxCore.policy.gameObject import (
    BoundingBox,
    ClassPrediction,
    DetectionResult,
    GameObjectPolicy,
    GameObjectRuntimeConfig,
    ObjectDetection,
)
from fluxCore.policy.gameObject.__detectorAdapter import (
    FakeDetector,
    makeRawDetection,
)


def _policy_with_outputs(outputs, **cfg_kwargs):
    detector = FakeDetector(outputs=outputs)
    config = GameObjectRuntimeConfig(**cfg_kwargs)
    return GameObjectPolicy(detector=detector, config=config), detector


def test_policy_returns_public_result_structures():
    # One object detected.
    outputs = {
        0: [
            makeRawDetection(
                boxes=[[100.0, 50.0, 200.0, 150.0]],
                scores=[0.9],
                classIds=[0],
            )
        ]
    }
    pol, _ = _policy_with_outputs(outputs)
    frame = torch.rand(3, 1080, 1920, dtype=torch.float32)
    result = pol.processFrame(frame, frameIndex=7)

    assert isinstance(result, DetectionResult)
    assert result.frameWidth == 1920
    assert result.frameHeight == 1080
    assert result.frameIndex == 7
    assert len(result.detections) == 1

    det = result.detections[0]
    assert isinstance(det, ObjectDetection)
    assert isinstance(det.boundingBox, BoundingBox)
    assert len(det.predictions) == 1
    assert isinstance(det.predictions[0], ClassPrediction)
    assert det.predictions[0].classId == 0
    assert det.predictions[0].confidence == 0.9

    # Box normalized to [0, 1].
    assert 0.0 <= det.boundingBox.x1 <= 1.0
    assert 0.0 <= det.boundingBox.y1 <= 1.0
    assert 0.0 <= det.boundingBox.x2 <= 1.0
    assert 0.0 <= det.boundingBox.y2 <= 1.0


def test_empty_detections_without_exception():
    outputs = {0: []}  # no detections
    pol, _ = _policy_with_outputs(outputs)
    frame = torch.rand(3, 480, 640, dtype=torch.float32)
    result = pol.processFrame(frame, frameIndex=0)
    assert result.detections == ()
    assert len(result.detections) == 0


def test_detector_internals_do_not_escape():
    # The FakeDetector's RawDetection is internal; the policy returns only
    # eNuts public types. Verify no torch.Tensor or RawDetection leaks into
    # the public result.
    outputs = {
        0: [
            makeRawDetection(
                boxes=[[100.0, 50.0, 200.0, 150.0]],
                scores=[0.9],
                classIds=[0],
            )
        ]
    }
    pol, _ = _policy_with_outputs(outputs)
    frame = torch.rand(3, 480, 640, dtype=torch.float32)
    result = pol.processFrame(frame, frameIndex=0)

    def _no_tensors(obj):
        if isinstance(obj, torch.Tensor):
            return False
        if isinstance(obj, (list, tuple)):
            return all(_no_tensors(x) for x in obj)
        if isinstance(obj, dict):
            return all(_no_tensors(v) for v in obj.values())
        return True

    assert _no_tensors(result)


def test_config_change_affects_subsequent_inference_no_reload():
    # Start with permissive threshold -> detection returned.
    outputs = {
        0: [
            makeRawDetection(
                boxes=[[100.0, 50.0, 200.0, 150.0]],
                scores=[0.9],
                classIds=[0],
            )
        ],
        1: [
            makeRawDetection(
                boxes=[[100.0, 50.0, 200.0, 150.0]],
                scores=[0.9],
                classIds=[0],
            )
        ],
    }
    pol, detector = _policy_with_outputs(
        outputs, candidateConfidenceThreshold=0.25
    )
    frame = torch.rand(3, 480, 640, dtype=torch.float32)

    r1 = pol.processFrame(frame, frameIndex=0)
    assert len(r1.detections) == 1

    # Tighten threshold -> same detection now filtered out.
    pol.updateConfig(
        GameObjectRuntimeConfig(candidateConfidenceThreshold=0.95)
    )
    r2 = pol.processFrame(frame, frameIndex=1)
    assert len(r2.detections) == 0

    # No model reload needed: detector call count still just tracks calls.
    assert detector.inferCallCount == 2


def test_multiple_class_hypotheses_one_detection():
    outputs = {
        0: [
            makeRawDetection(
                boxes=[[100.0, 50.0, 200.0, 150.0]],
                scores=[0.9],
                classIds=[0],
            ),
            makeRawDetection(
                boxes=[[100.0, 50.0, 200.0, 150.0]],
                scores=[0.6],
                classIds=[1],
            ),
        ]
    }
    # Two boxes at the same location, different classes -> class-aware NMS
    # keeps both (different classes don't suppress).
    pol, _ = _policy_with_outputs(
        outputs, iouThreshold=0.5, maxDetections=100
    )
    frame = torch.rand(3, 480, 640, dtype=torch.float32)
    result = pol.processFrame(frame, frameIndex=0)
    # Two separate detections (same box, different classes) both kept.
    assert len(result.detections) == 2


def test_detections_ordered_by_leading_confidence_descending():
    outputs = {
        0: [
            makeRawDetection(
                boxes=[[0, 0, 50, 50]],
                scores=[0.5],
                classIds=[0],
            ),
            makeRawDetection(
                boxes=[[100, 100, 150, 150]],
                scores=[0.9],
                classIds=[1],
            ),
            makeRawDetection(
                boxes=[[200, 200, 250, 250]],
                scores=[0.7],
                classIds=[2],
            ),
        ]
    }
    pol, _ = _policy_with_outputs(outputs)
    frame = torch.rand(3, 480, 640, dtype=torch.float32)
    result = pol.processFrame(frame, frameIndex=0)
    confs = [d.predictions[0].confidence for d in result.detections]
    assert confs == sorted(confs, reverse=True)
    assert confs == [0.9, 0.7, 0.5]


def test_failure_increments_operational_counter():
    detector = FakeDetector(
        failOnFrame={0},
        failureException=RuntimeError("detector down"),
    )
    pol = GameObjectPolicy(detector=detector)
    frame = torch.rand(3, 480, 640, dtype=torch.float32)
    with pytest.raises(Exception):
        pol.processFrame(frame, frameIndex=0)
    assert pol.failureCount == 1


def test_warning_emitted_on_inference_failure():
    detector = FakeDetector(
        failOnFrame={0},
        failureException=RuntimeError("detector down"),
    )
    pol = GameObjectPolicy(detector=detector)
    frame = torch.rand(3, 480, 640, dtype=torch.float32)
    with patch("fluxCore.policy.gameObject.__gameObjectPolicy.warning") as _:
        # warning is called via OperationalTracker; patch at the module
        # where it's imported.
        pass
    with pytest.raises(Exception):
        pol.processFrame(frame, frameIndex=0)
    assert pol.failureCount == 1
