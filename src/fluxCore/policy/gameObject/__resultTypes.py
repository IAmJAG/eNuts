# ==================================================================================
# Public result contract for the eNuts game-object detection policy.
#
# These structures are independent of any detector implementation (YOLO26 or
# otherwise). Detector-specific output formats are converted to/from these
# types exclusively inside the policy adapter.
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from dataclasses import dataclass
from typing import Tuple


# ==================================================================================
@dataclass(frozen=True)
class ClassPrediction:
    """A single class hypothesis for one localized object.

    classId is a positional integer interpreted through the taxonomy metadata
    belonging to the model that produced the result. confidence is in [0, 1].
    """

    classId: int
    confidence: float

# ==================================================================================
@dataclass(frozen=True)
class BoundingBox:
    """Normalized XYXY bounding box in the original frame coordinate space.

    Each coordinate is in [0, 1]. (x1, y1) is top-left, (x2, y2) is bottom-right.
    """

    x1: float
    y1: float
    x2: float
    y2: float

# ==================================================================================
@dataclass(frozen=True)
class ObjectDetection:
    """One localized object with one box and one or more ranked class hypotheses.

    Alternative class hypotheses belong to one detection; they are never
    represented as duplicate boxes.
    """

    boundingBox: BoundingBox
    predictions: Tuple[ClassPrediction, ...]

# ==================================================================================
@dataclass(frozen=True)
class DetectionResult:
    """One result per input frame.

    frameWidth / frameHeight describe the original input frame.
    frameIndex is supplied by the caller and does not imply persistent identity.
    detections may be empty when no objects are detected.
    """

    frameWidth: int
    frameHeight: int
    frameIndex: int
    detections: Tuple[ObjectDetection, ...]
