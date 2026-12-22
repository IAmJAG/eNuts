# ==================================================================================
# src/fluxCore/policy/gameObject/__init__.py
# ==================================================================================
# Public API for the eNuts game-object detection policy.
# ==================================================================================
from __future__ import annotations

from .__detectorAdapter import (
    Detector,
    FakeDetector,
    RawDetection,
    makeRawDetection,
)
from .__resultTypes import (
    BoundingBox,
    ClassPrediction,
    DetectionResult,
    ObjectDetection,
)
from .__runtimeConfig import GameObjectRuntimeConfig, RetentionMode
from .__gameObjectPolicy import GameObjectPolicy

__all__ = [
    "Detector",
    "FakeDetector",
    "RawDetection",
    "makeRawDetection",
    "BoundingBox",
    "ClassPrediction",
    "DetectionResult",
    "ObjectDetection",
    "GameObjectRuntimeConfig",
    "RetentionMode",
    "GameObjectPolicy",
]
