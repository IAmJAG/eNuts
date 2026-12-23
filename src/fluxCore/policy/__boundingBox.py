# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from torch import Tensor

# ====================================================================================================
from ..types.interface.policy.boundingBoxes import iBoundingBox


# ====================================================================================================
class BoundingBox(iBoundingBox):
    def __init__( self, box: Tensor, classScores: Tensor,
    ) -> None:
        super().__init__((box, classScores))

    @property
    def box(self) -> Tensor:
        return self[0]

    @property
    def score(self) -> Tensor:
        return self[1]
