# ==================================================================================
from __future__ import annotations

from pathlib import Path

# ==================================================================================
from re import IGNORECASE, fullmatch
from typing import Dict, Optional, Union

# ==================================================================================
import torch

# ==================================================================================
from torch import Tensor
from torch import device as torchDevice
from torch.nn import Module
from ultralytics import YOLO

# ==================================================================================
from ...types.interface.policy.boundingBoxes import iBoundingBoxes
from ...types.interface.policy.gameObject import iDetector
from ..__boundingBoxes import BoundingBoxes

# ==================================================================================
DEFAULT_YOLO: str = "yolo26n.pt"
# ==================================================================================


# ==================================================================================
class GameObject(iDetector, YOLO):
    VERSION: str = "0.0.1"

    def __init__(
        self,
        weights: Optional[str] = DEFAULT_YOLO,
        device: str | torch.device = "cuda:0",
    ) -> None:
        self._device = torch.device(device)

        assert self._device.type != "cuda" or torch.cuda.is_available(), (
            "CUDA is not available"
        )

        weights = DEFAULT_YOLO if weights is None else str(weights).strip()

        yolo: YOLO | Module
        if fullmatch(r"yolo.+(?:\.pt)?", weights, IGNORECASE):
            yolo = YOLO(weights)

        elif Path(weights).is_file():
            self.load(weights, self._device)
            return

        else:
            raise ValueError(
                f"Invalid weights: '{weights}'. Expected a YOLO model identifier "
                "or an existing checkpoint path."
            )

        self._module: YOLO | Module = yolo.model.to(self._device)
        assert hasattr(self._module, "end2end"), (
            "Loaded model does not expose the YOLO26 end2end setting"
        )

        self._module.end2end = False
        self._module.eval()

        head = self._module.model[-1]
        assert hasattr(head, "nc"), (
            "Loaded model does not expose a detection class count"
        )

        self._classes = int(head.nc)
        assert self._classes > 0, "Invalid YOLO26 class count"

    # ------------------------------------------------------------------
    @property
    def classes(self) -> int:
        return self._classes

    @property
    def device(self) -> torch.device:
        return self._device

    # ------------------------------------------------------------------
    def infer(self, batch: Tensor) -> list[iBoundingBoxes]:
        device: torchDevice = self._device

        assert batch.ndim == 4, f"Expected BCHW input, got {tuple(batch.shape)}"
        assert batch.device == device, f"Expected input on {device}, got {batch.device}"
        assert batch.shape[1] == 3, "Expected three RGB channels"

        self._module.eval()
        with torch.inference_mode():
            output = self._module(batch)

        return self._decode(output)

    # ------------------------------------------------------------------
    def _decode(self, output) -> list[iBoundingBoxes]:
        if not isinstance(output, tuple) or len(output) != 2:
            raise RuntimeError(
                "Unexpected YOLO26 output structure. "
                "Expected (predictions, raw_features)."
            )

        predictions, _ = output
        assert isinstance(predictions, Tensor), "YOLO26 predictions must be a Tensor"
        assert predictions.ndim == 3, (
            f"Expected [B, 4+NC, N], got {tuple(predictions.shape)}"
        )

        batchSize, channels, _ = predictions.shape
        expectedChannels = 4 + self._classes

        assert channels == expectedChannels, (
            f"Expected {expectedChannels} prediction channels, got {channels}"
        )

        # [B, 4+NC, N] -> [B, N, 4+NC]
        predictions = predictions.transpose(1, 2)

        # Extract decoded center-based boxes.
        xywh = predictions[..., :4]

        cx = xywh[..., 0]
        cy = xywh[..., 1]
        width = xywh[..., 2]
        height = xywh[..., 3]

        # Convert XYWH -> XYXY.
        boxes = torch.stack(
            (
                cx - width * 0.5,
                cy - height * 0.5,
                cx + width * 0.5,
                cy + height * 0.5,
            ),
            dim=-1,
        )

        # YOLO26 inference already applies sigmoid to class scores.
        scores = predictions[..., 4:]

        assert torch.isfinite(boxes).all(), "YOLO26 produced non-finite boxes"
        assert torch.isfinite(scores).all(), "YOLO26 produced non-finite class scores"

        if torch.any(scores < 0) or torch.any(scores > 1):
            raise RuntimeError(
                "YOLO26 class scores are outside the expected [0, 1] range"
            )

        return [
            BoundingBoxes(boxes=boxes[index], scores=scores[index])
            for index in range(batchSize)
        ]

    # ------------------------------------------------------------------
    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        torch.save(
            {
                "VERSION": self.VERSION,
                "MODELSTATE": self._module.state_dict(),
            },
            path,
        )

    # ------------------------------------------------------------------
    def load(
        self, path: str | Path, device: Optional[Union[str, torchDevice]] = "cuda:0"
    ) -> None:
        cls: type[iDetector] = self.__class__
        device = torch.device(device)

        assert device.type != "cuda" or torch.cuda.is_available(), "CUDA is not available"

        model: Dict = torch.load(path, map_location=device, weights_only=False)
        assert isinstance(model, dict), "Invalid policy checkpoint"

        version = model.get("VERSION")
        assert version == cls.VERSION, f"Unsupported policy checkpoint version: {version!r}"
        assert "MODELSTATE" in model, "Policy checkpoint missing MODELSTATE"

        yolo: YOLO = YOLO(DEFAULT_YOLO)
        self._module: YOLO = yolo.model.to(device)

        self._module.load_state_dict(model["MODELSTATE"])

        assert hasattr(self._module, "end2end"), "Loaded model does not expose the YOLO26 end2end setting"

        self._module.end2end = False
        self._module.eval()

        head = self._module.model[-1]
        assert hasattr(head, "nc"), "Loaded model does not expose a detection class count"

        self._classes = int(head.nc)

        assert self._classes > 0, "Invalid YOLO26 class count"
        self._device = device
