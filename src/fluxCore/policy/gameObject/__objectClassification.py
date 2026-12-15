# ==================================================================================
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping


# ==================================================================================
@dataclass(frozen=True)
class ObjectClassification:
    categoryId: str
    confidence: float
    attributes: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.categoryId:
            raise ValueError("categoryId cannot be empty.")

        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1.")
