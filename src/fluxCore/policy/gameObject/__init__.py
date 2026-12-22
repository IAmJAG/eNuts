# ==================================================================================
# Public API for the eNuts game-object detection policy.
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from .__detectorAdapter import (
    Detector,
    FakeDetector,
)
from .__exceptions import GameObjectInputError
from .__resultTypes import (
    BoundingBox,
    ClassPrediction,
    DetectionResult,
    ObjectDetection,
)
from .__runtimeConfig import GameObjectRuntimeConfig, RetentionMode

# ==================================================================================
__all__ = [
    "Detector",
    "FakeDetector",
    "GameObjectInputError",
    "BoundingBox",
    "ClassPrediction",
    "DetectionResult",
    "ObjectDetection",
    "GameObjectRuntimeConfig",
    "RetentionMode",
    "GameObjectPolicy",
]
