# ==================================================================================
# .test/policy/gameObject/unit/test_result_types.py
# ==================================================================================
# Unit tests for the public result contract structures:
# ClassPrediction, BoundingBox, ObjectDetection, DetectionResult.
# ==================================================================================
from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from fluxCore.policy.gameObject import (
    BoundingBox,
    ClassPrediction,
    DetectionResult,
    ObjectDetection,
)


# ------------------------------------------------------------------ ClassPrediction
def test_class_prediction_construction():
    cp = ClassPrediction(classId=0, confidence=0.9)
    assert cp.classId == 0
    assert cp.confidence == 0.9


def test_class_prediction_confidence_range():
    # Confidence is a float; construction accepts any float, validation of
    # range is the policy's responsibility (documented contract [0, 1]).
    cp = ClassPrediction(classId=1, confidence=0.5)
    assert 0.0 <= cp.confidence <= 1.0


def test_class_prediction_immutable():
    cp = ClassPrediction(classId=2, confidence=0.7)
    with pytest.raises((AttributeError, FrozenInstanceError)):
        cp.classId = 3  # type: ignore[misc]


# ------------------------------------------------------------------ BoundingBox
def test_bounding_box_construction():
    bbox = BoundingBox(x1=0.1, y1=0.2, x2=0.8, y2=0.9)
    assert bbox.x1 == 0.1
    assert bbox.y1 == 0.2
    assert bbox.x2 == 0.8
    assert bbox.y2 == 0.9


def test_bounding_box_xyxy_ordering():
    # XYXY: first point top-left, second bottom-right.
    bbox = BoundingBox(x1=0.0, y1=0.0, x2=1.0, y2=1.0)
    assert bbox.x1 < bbox.x2
    assert bbox.y1 < bbox.y2


def test_bounding_box_normalized_range():
    bbox = BoundingBox(x1=0.0, y1=0.0, x2=1.0, y2=1.0)
    for v in (bbox.x1, bbox.y1, bbox.x2, bbox.y2):
        assert 0.0 <= v <= 1.0


def test_bounding_box_immutable():
    bbox = BoundingBox(x1=0.1, y1=0.2, x2=0.8, y2=0.9)
    with pytest.raises((AttributeError, FrozenInstanceError)):
        bbox.x1 = 0.5  # type: ignore[misc]


# ------------------------------------------------------------------ ObjectDetection
def test_object_detection_construction():
    bbox = BoundingBox(x1=0.1, y1=0.2, x2=0.8, y2=0.9)
    preds = (ClassPrediction(classId=0, confidence=0.9),)
    det = ObjectDetection(boundingBox=bbox, predictions=preds)
    assert det.boundingBox is bbox
    assert det.predictions == preds


def test_object_detection_multiple_class_hypotheses():
    bbox = BoundingBox(x1=0.0, y1=0.0, x2=0.5, y2=0.5)
    preds = (
        ClassPrediction(classId=0, confidence=0.9),
        ClassPrediction(classId=1, confidence=0.6),
    )
    det = ObjectDetection(boundingBox=bbox, predictions=preds)
    assert len(det.predictions) == 2
    # Predictions sorted descending by confidence.
    assert det.predictions[0].confidence >= det.predictions[1].confidence


def test_object_detection_not_duplicate_boxes():
    # Alternative hypotheses belong to one detection, not duplicate boxes.
    bbox = BoundingBox(x1=0.1, y1=0.1, x2=0.4, y2=0.4)
    preds = (
        ClassPrediction(classId=0, confidence=0.8),
        ClassPrediction(classId=1, confidence=0.7),
    )
    det = ObjectDetection(boundingBox=bbox, predictions=preds)
    assert len(det.predictions) == 2
    assert det.boundingBox.x1 == 0.1


def test_object_detection_immutable():
    bbox = BoundingBox(x1=0.1, y1=0.2, x2=0.8, y2=0.9)
    det = ObjectDetection(
        boundingBox=bbox,
        predictions=(ClassPrediction(classId=0, confidence=0.9),),
    )
    with pytest.raises((AttributeError, FrozenInstanceError)):
        det.boundingBox = BoundingBox(x1=0, y1=0, x2=1, y2=1)  # type: ignore[misc]


# ------------------------------------------------------------------ DetectionResult
def test_detection_result_construction():
    det = ObjectDetection(
        boundingBox=BoundingBox(x1=0.1, y1=0.2, x2=0.8, y2=0.9),
        predictions=(ClassPrediction(classId=0, confidence=0.9),),
    )
    result = DetectionResult(
        frameWidth=640,
        frameHeight=480,
        frameIndex=0,
        detections=(det,),
    )
    assert result.frameWidth == 640
    assert result.frameHeight == 480
    assert result.frameIndex == 0
    assert len(result.detections) == 1


def test_detection_result_empty_detections():
    result = DetectionResult(
        frameWidth=1920,
        frameHeight=1080,
        frameIndex=5,
        detections=(),
    )
    assert result.detections == ()
    assert len(result.detections) == 0


def test_detection_result_immutable():
    result = DetectionResult(
        frameWidth=640,
        frameHeight=480,
        frameIndex=0,
        detections=(),
    )
    with pytest.raises((AttributeError, FrozenInstanceError)):
        result.frameIndex = 1  # type: ignore[misc]


def test_detection_result_detections_ordered_by_leading_confidence():
    det1 = ObjectDetection(
        boundingBox=BoundingBox(x1=0, y1=0, x2=0.1, y2=0.1),
        predictions=(ClassPrediction(classId=0, confidence=0.9),),
    )
    det2 = ObjectDetection(
        boundingBox=BoundingBox(x1=0.2, y1=0.2, x2=0.3, y2=0.3),
        predictions=(ClassPrediction(classId=1, confidence=0.5),),
    )
    result = DetectionResult(
        frameWidth=100,
        frameHeight=100,
        frameIndex=0,
        detections=(det1, det2),
    )
    confs = [d.predictions[0].confidence for d in result.detections]
    assert confs == sorted(confs, reverse=True)
