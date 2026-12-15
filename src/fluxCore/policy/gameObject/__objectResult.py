# ==================================================================================
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


# ==================================================================================
@dataclass(frozen=True)
class ObjectResult:
    recordId: str
    trackId: str
    boundingBox: tuple[float, float, float, float]
    categoryId: str | None
    categoryPath: tuple[str, ...]
    detectionConfidence: float
    classificationConfidence: float | None
    firstSeenFrame: int
    lastSeenFrame: int
    visible: bool
    attributes: Mapping[str, Any]
