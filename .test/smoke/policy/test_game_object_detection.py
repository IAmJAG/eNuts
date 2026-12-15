# ==================================================================================
"""Detection smoke tests (ObjectDetection validation)."""

from __future__ import annotations

import pytest

from fluxCore.policy.gameObject import ObjectDetection

# ==================================================================================
def test_detection_valid() -> None:
    """A well-formed detection constructs without error."""
    d = ObjectDetection(
        trackId="t1",
        boundingBox=(0.0, 0.0, 10.0, 10.0),
        confidence=0.5,
    )
    assert d.trackId == "t1"
    assert d.confidence == 0.5


# ==================================================================================
@pytest.mark.parametrize(
    "bad",
    [
        {"trackId": "", "boundingBox": (0.0, 0.0, 1.0, 1.0), "confidence": 0.5},
        {"trackId": "t", "boundingBox": (0.0, 0.0), "confidence": 0.5},
        {"trackId": "t", "boundingBox": (0.0, 0.0, float("nan"), 1.0), "confidence": 0.5},
        {"trackId": "t", "boundingBox": (1.0, 1.0, 0.0, 1.0), "confidence": 0.5},
        {"trackId": "t", "boundingBox": (0.0, 0.0, 1.0, 0.0), "confidence": 0.5},
        {"trackId": "t", "boundingBox": (0.0, 0.0, 1.0, 1.0), "confidence": -0.1},
        {"trackId": "t", "boundingBox": (0.0, 0.0, 1.0, 1.0), "confidence": 1.5},
    ],
    ids=[
        "empty-trackId",
        "boundingBox-not-four",
        "boundingBox-nan",
        "x2-le-x1",
        "y2-le-y1",
        "confidence-below-zero",
        "confidence-above-one",
    ],
)
def test_detection_invalid_rejected(bad: dict) -> None:
    """Invalid detections raise ValueError from __post_init__."""
    with pytest.raises(ValueError):
        ObjectDetection(**bad)


# ==================================================================================
def test_detection_confidence_bounds_inclusive() -> None:
    """Confidence of exactly 0.0 and 1.0 are accepted."""
    ObjectDetection(trackId="t", boundingBox=(0.0, 0.0, 1.0, 1.0), confidence=0.0)
    ObjectDetection(trackId="t", boundingBox=(0.0, 0.0, 1.0, 1.0), confidence=1.0)
