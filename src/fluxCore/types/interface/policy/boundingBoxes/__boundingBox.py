# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from torch import Tensor


# ==================================================================================
class iBoundingBox(list[Tensor]):
    @property
    def box(self) -> Tensor: ...

    @property
    def score(self) -> Tensor: ...
