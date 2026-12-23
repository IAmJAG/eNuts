# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from torch import Tensor
from torch import device as torchDevice

# ==================================================================================
from ..__policy import iPolicy
from ..boundingBoxes import iBoundingBoxes


# ==================================================================================
@runtime_checkable
class iDetector(iPolicy, Protocol):
    VERSION: str = "0.0.0"
    def infer(self, batch: Tensor) -> list[iBoundingBoxes]: ...
    @property
    def classes(self) -> int: ...
    @property
    def device(self) -> torchDevice: ...