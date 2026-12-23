# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from torch import Tensor


# ==================================================================================
@runtime_checkable
class iBoundingBox(list[Tensor], Protocol):
    @property
    def box(self) -> Tensor: ...

    @property
    def score(self) -> Tensor: ...
