# ==================================================================================
# Public API for the eNuts game-object detection policy.
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from .__detectorAdapter import (
    Detector,
    FakeDetector,
    RawDetection,
    makeRawDetection,
)
from .__exceptions import GameObjectInputError
from .__gameObjectPolicy import GameObjectPolicy
from .__preprocessing import (
    letterboxResize,
    preprocessBatch,
    restoreBoxes,
)
from .__resultTypes import (
    BoundingBox,
    ClassPrediction,
    DetectionResult,
    ObjectDetection,
)
from .__runtimeConfig import GameObjectRuntimeConfig, RetentionMode

# ==================================================================================
__all__ = [
    "Detector", "FakeDetector", "RawDetection", "makeRawDetection", 
    "GameObjectInputError", "letterboxResize", "restoreBoxes", "preprocessBatch",
    "BoundingBox", "ClassPrediction", "DetectionResult", "ObjectDetection",
    "GameObjectRuntimeConfig", "RetentionMode", "GameObjectPolicy",
]
