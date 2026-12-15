# ==================================================================================
"""Shared fakes and fixtures for gameObject policy smoke tests."""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from fluxCore.policy.gameObject import (
    ObjectClassification,
    ObjectDetection,
)
from fluxCore.types.interface.policy.gameObject import (
    iObjectTaxonomy,
)


# ==================================================================================
class FakeDetector:
    """Stand-in iObjectDetector returning a fixed list of detections."""

    def __init__(self, detections: Sequence[ObjectDetection]) -> None:
        self._detections = list(detections)
        self.calls: list[tuple[Any, str, str]] = []

    def DetectAndTrack(
        self, frame: Any, screenId: str, sessionId: str
    ) -> Sequence[ObjectDetection]:
        self.calls.append((frame, screenId, sessionId))
        return list(self._detections)


# ==================================================================================
class FakeClassifier:
    """Stand-in iObjectClassifier returning per-trackId classifications (or None)."""

    def __init__(
        self, classifications: Mapping[str, ObjectClassification | None] | None = None
    ) -> None:
        self._classifications = dict(classifications or {})
        self.calls: list[tuple[Any, ObjectDetection, Any]] = []

    def Classify(
        self, frame: Any, detection: ObjectDetection, taxonomy: iObjectTaxonomy
    ) -> ObjectClassification | None:
        self.calls.append((frame, detection, taxonomy))
        return self._classifications.get(detection.trackId)


# ==================================================================================
def makeDetection(
    trackId: str = "track-1",
    boundingBox: tuple[float, float, float, float] = (0.0, 0.0, 10.0, 10.0),
    confidence: float = 0.9,
    metadata: Mapping[str, Any] | None = None,
) -> ObjectDetection:
    return ObjectDetection(
        trackId=trackId,
        boundingBox=boundingBox,
        confidence=confidence,
        metadata=dict(metadata or {}),
    )


# ==================================================================================
def makeClassification(
    categoryId: str = "cat-a",
    confidence: float = 0.8,
    attributes: Mapping[str, Any] | None = None,
) -> ObjectClassification:
    return ObjectClassification(
        categoryId=categoryId,
        confidence=confidence,
        attributes=dict(attributes or {}),
    )
