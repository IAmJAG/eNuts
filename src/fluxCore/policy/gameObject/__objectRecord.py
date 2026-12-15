# ==================================================================================
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# ==================================================================================
@dataclass
class ObjectRecord:
    recordId: str
    screenId: str
    sessionId: str
    trackId: str
    boundingBox: tuple[float, float, float, float]
    categoryId: str | None
    categoryPath: tuple[str, ...]
    detectionConfidence: float
    classificationConfidence: float | None
    firstSeenFrame: int
    lastSeenFrame: int
    visible: bool = True
    attributes: dict[str, Any] = field(default_factory=dict)
