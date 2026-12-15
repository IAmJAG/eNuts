# ==================================================================================
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# ==================================================================================
@dataclass(frozen=True)
class YoloDetectorConfig:
    """Configuration for the YOLO object detector adapter.

    Holds detector settings without loading any model weights.
    """

    modelPath: str
    confidenceThreshold: float = 0.25
    iouThreshold: float = 0.45
    imageSize: int = 640
    device: str = ""
    maxDetections: int = 300
    trackerConfig: str | None = None
    classes: list[int] | None = None

    def __post_init__(self) -> None:
        if not self.modelPath:
            raise ValueError("modelPath cannot be empty.")

        if not 0.0 <= self.confidenceThreshold <= 1.0:
            raise ValueError("confidenceThreshold must be between 0 and 1.")

        if not 0.0 <= self.iouThreshold <= 1.0:
            raise ValueError("iouThreshold must be between 0 and 1.")

        if self.imageSize <= 0:
            raise ValueError("imageSize must be positive.")

        if self.maxDetections <= 0:
            raise ValueError("maxDetections must be positive.")

        if not self.device:
            object.__setattr__(self, "device", "cpu")

        if self.classes is not None:
            object.__setattr__(
                self, "classes", list(dict.fromkeys(self.classes))
            )
