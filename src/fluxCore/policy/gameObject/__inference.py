# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Optional, Union

# ==================================================================================
import numpy as np
import torch

# ==================================================================================
from torch import Tensor

# ==================================================================================
from .__gameObjectCore import DEFAULT_YOLO, GameObjectCore
from .__utilities import DEFAULT_CONFIDENCE

# ==================================================================================


class Inference:
    """Convenience wrapper around a :class:`GameObjectCore` detector.

    Accepts raw frames (NumPy HWC or PyTorch NCHW/CHW tensors) in either
    ``[0, 255]`` integer or ``[0, 1]`` float form, runs letterBox + YOLO
    inference through the wrapped detector, and returns one result list per
    input image.

    ``GameObjectCore.infer`` already batches internally; this wrapper exists to
    normalize heterogeneous frame inputs and to expose per-image results
    without callers managing batch dimensions or letterBox geometry.
    """

    def __init__(
        self,
        detector: Optional[GameObjectCore] = None,
        weights: Optional[str] = DEFAULT_YOLO,
        device: str | torch.device = "cpu",
    ) -> None:
        if detector is not None:
            self._detector = detector
        else:
            self._detector = GameObjectCore(weights, device)

    @property
    def detector(self) -> GameObjectCore:
        return self._detector

    @property
    def classes(self) -> int:
        return self._detector.classes

    @property
    def device(self) -> torch.device:
        return self._detector.device

    # ==============================================================================
    def infer(
        self,
        images: Union[np.ndarray, Tensor, list[Union[np.ndarray, Tensor]]],
        conf: float = DEFAULT_CONFIDENCE,
    ) -> list:
        """Run detection on one or more images.

        Returns a per-image list of :class:`iBoundingBoxes` (one list per input
        image, in input order).
        """
        if isinstance(images, (np.ndarray, Tensor)):
            images = [images]

        results: list = []
        for image in images:
            batch = self._toBatchTensor(image)
            results.append(self._detector.infer(batch, conf=conf))

        return results

    def inferImage(
        self,
        image: Union[np.ndarray, Tensor],
        conf: float = DEFAULT_CONFIDENCE,
    ):
        """Run detection on a single image; returns its :class:`iBoundingBoxes`."""
        return self.infer([image], conf=conf)[0]

    # ==============================================================================
    @staticmethod
    def _toBatchTensor(image: Union[np.ndarray, Tensor]) -> Tensor:
        if isinstance(image, np.ndarray):
            if image.ndim != 3 or image.shape[2] not in (1, 3, 4):
                raise ValueError(f"Expected HWC image with 1/3/4 channels, got {image.shape}")

            # YOLO expects three channels; replicate grayscale and drop alpha.
            if image.shape[2] == 1:
                image = np.repeat(image, 3, axis=2)
            elif image.shape[2] == 4:
                image = image[..., :3]

            tensor = torch.from_numpy(np.ascontiguousarray(image))
        else:
            tensor = image

        if tensor.ndim == 3:
            tensor = tensor.unsqueeze(0)
        if tensor.ndim != 4:
            raise ValueError(f"Expected NCHW batch, got shape {tuple(tensor.shape)}")

        tensor = tensor.to(dtype=torch.float32, device="cpu")

        # GameObjectCore.letterBox divides by 255, so [0, 1] float frames are
        # rescaled to [0, 255]; integer frames are cast as-is.
        if tensor.max() <= 1.0:
            tensor = tensor * 255.0

        return tensor
