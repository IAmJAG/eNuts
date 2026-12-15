# ==================================================================================
from __future__ import annotations

from typing import Any, Mapping, Protocol


# ==================================================================================
class iObjectClassification(Protocol):
    categoryId: str
    confidence: float
    attributes: Mapping[str, Any]
