# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from pathlib import Path
from re import IGNORECASE, fullmatch
from typing import Dict, Optional, Union

# ====================================================================================================
import torch

# ====================================================================================================
from torch import Tensor
from torch import device as torchDevice
from torch.nn import Module
from ultralytics import YOLO

# ====================================================================================================
from ...types.interface.policy.boundingBoxes import iBoundingBoxes
from ...types.interface.policy.gameObject import iDetector
from ..__boundingBoxes import BoundingBoxes

# ====================================================================================================
DEFAULT_YOLO: str = "yolo26n.pt"
# ====================================================================================================

# ====================================================================================================
class GameObjectCore(iDetector):
    VERSION: str = "0.0.1"
    def __init__(self, weights: Optional[str] = DEFAULT_YOLO, device: str | torchDevice = "cpu") -> None:
        targetDevice = torchDevice(device)
        assert targetDevice.type != "cuda" or torch.cuda.is_available(), (
            "CUDA is not available"
        )

        weights = DEFAULT_YOLO if weights is None else str(weights).strip()        

        if Path(weights).is_file():
            self.load(weights, targetDevice)
            return

        if not fullmatch(r"yolo.+(?:\.pt)?", weights, IGNORECASE):
            raise ValueError(
                f"Invalid weights: '{weights}'. Expected a YOLO model identifier or checkpoint path."
            )

        yolo = YOLO(weights)
        self._module: Module = yolo.model.to(targetDevice)
        self._module.eval()

        self._device = targetDevice
        self._warmup()

    @property
    def classes(self) -> int:
        module: Module = self._module
        return int(getattr(module, "model", [module])[-1].nc)        

    @property
    def device(self) -> torch.device:
        return self._device

    def _warmup(self) -> None:
        if self._device.type != "cuda": return
        device: torchDevice = self._device

        with torch.inference_mode():
            dummy = torch.zeros(
                (1, 3, 384, 640),
                device=device,
                dtype=next(self._module.parameters()).dtype,
            )
            self._module(dummy)
        torch.cuda.synchronize(device)

    def infer(self, batch: Tensor) -> list[iBoundingBoxes]:
        module: Module = self._module
        device: torchDevice = self._device

        module.eval()        
        dtype = next(module.parameters()).dtype
        with torch.inference_mode(): output = self._module(batch.to(device=device, dtype=dtype))
        return self._decode(output)

    def _decode(self, output) -> list[iBoundingBoxes]:
        predictions = output[0] if isinstance(output, (tuple, list)) else output
        
        assert isinstance(predictions, Tensor) and predictions.ndim == 3, (
            "Expected [B, 4+NC, N] predictions tensor"
        )

        predictions = predictions.float()
        batchSize, channels, _ = predictions.shape
        assert channels == 4 + self.classes, (f"Expected {4 + self.classes} channels, got {channels}")

        preds = predictions.transpose(1, 2)
        cx, cy, w, h = preds[..., 0], preds[..., 1], preds[..., 2], preds[..., 3]
        boxes = torch.stack(
            (cx - w * 0.5, cy - h * 0.5, cx + w * 0.5, cy + h * 0.5), dim=-1
        )
        scores = preds[..., 4:]

        return [BoundingBoxes(boxes=boxes[i], scores=scores[i]) for i in range(batchSize)]

    def save(self, path: str | Path) -> None:
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "VERSION": self.VERSION,
                "MODELSTATE": self._module.state_dict(),
            },
            out,
        )

    def load(self, path: str | Path, device: Optional[Union[str, torchDevice]] = "cpu") -> None:
        targetDevice = torch.device("cpu" if device is None else device)
        
        assert targetDevice.type != "cuda" or torch.cuda.is_available(), ("CUDA is not available")

        checkpoint: Dict = torch.load(path, map_location=targetDevice, weights_only=False)
        assert isinstance(checkpoint, dict) and checkpoint.get("VERSION") == self.VERSION, ("Invalid checkpoint")
        assert "MODELSTATE" in checkpoint, "Checkpoint missing MODELSTATE"

        module: Module = YOLO(DEFAULT_YOLO).model
        incompatible = module.load_state_dict(checkpoint["MODELSTATE"], strict=False)
        if incompatible.missing_keys or incompatible.unexpected_keys:
            raise RuntimeError(
                f"Checkpoint mismatch (missing={len(incompatible.missing_keys)}, "
                f"unexpected={len(incompatible.unexpected_keys)})"
            )

        module.to(targetDevice).eval()
        self._module = module        
        self._device = targetDevice
        self._warmup()
