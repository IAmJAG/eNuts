# ==================================================================================
from __future__ import annotations

from dataclasses import dataclass, field
from math import isfinite
from typing import Any, Mapping


# ==================================================================================
@dataclass(frozen=True)
class ObjectDetection:
    trackId: str
    boundingBox: tuple[float, float, float, float]
    confidence: float
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.trackId:
            raise ValueError("trackId cannot be empty.")

        if len(self.boundingBox) != 4:
            raise ValueError("boundingBox must contain four coordinates.")

        if not all(isfinite(float(lValue)) for lValue in self.boundingBox):
            raise ValueError("boundingBox coordinates must be finite.")

        lX1, lY1, lX2, lY2 = self.boundingBox
        if lX2 <= lX1 or lY2 <= lY1:
            raise ValueError("boundingBox must have positive dimensions.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1.")
