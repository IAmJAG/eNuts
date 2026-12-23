# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from torch import Tensor

# ====================================================================================================
from ..types.interface.policy.boundingBoxes import iBoundingBox
from .__boundingBox import BoundingBox


# ====================================================================================================
class BoundingBoxes(list[iBoundingBox]):
    def __init__(self, boxes: Tensor, scores: Tensor) -> None:
        assert boxes.ndim == 2 and boxes.shape[1] == 4, f"boxes must have shape [N, 4], got {tuple(boxes.shape)}"
        assert scores.ndim == 2, "classScores must have shape [N, NC]"
        assert boxes.shape[0] == scores.shape[0], "boxes and classScores must have the same number of candidates"
        super().__init__(BoundingBox(boxes[index], scores[index]) for index in range(boxes.shape[0]))
