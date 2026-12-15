# ==================================================================================
from __future__ import annotations

from typing import Any, Mapping, Protocol


# ==================================================================================
class iObjectDetection(Protocol):
    trackId: str
    boundingBox: tuple[float, float, float, float]
    confidence: float
    metadata: Mapping[str, Any]
