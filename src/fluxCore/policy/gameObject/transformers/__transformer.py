# ====================================================================================================
from dataclasses import dataclass
from enum import Enum, auto

# ====================================================================================================
import torch
import torch.nn.functional as F


# ====================================================================================================
@dataclass
class TransformMetadata:
    originalWidth: int
    originalHeight: int
    resizedWidth: int
    resizedHeight: int
    scale: float
    padLeft: int
    padTop: int
    padRight: int
    padBottom: int

# ====================================================================================================
class YOLOImageTransformer:
    def __init__(self, width: int, height: int, fill: float = 114.0 / 255.0, sv: bool = True):
        if width <= 0 or height <= 0:
            raise ValueError("Target dimensions must be positive")

        if width % 32 != 0 or height % 32 != 0:
            raise ValueError("Target dimensions must be divisible by 32")

        self._width = width
        self._height = height
        self._fill = fill
        self._strictValidation = sv

    def __call__(self, images: torch.Tensor, colorOrder: str = "RGB") -> tuple[torch.Tensor, list[TransformMetadata]]:
        if not isinstance(images, torch.Tensor): raise TypeError("Expected a torch.Tensor")

        assert images.ndim == 4, "Expected a 4D image batch"
        assert images.is_cuda, "Expected a CUDA tensor"
        assert colorOrder not in ("RGB", "BGR"), "color_order must be RGB or BGR"
        
        firstIsChannel = images.shape[1] in (1, 3, 4)
        listIsChannel = images.shape[-1] in (1, 3, 4)

        if firstIsChannel and listIsChannel: raise ValueError("Ambiguous tensor layout")

        if firstIsChannel: pass  
        elif listIsChannel: images = images.permute(0, 3, 1, 2)
        else: raise ValueError("Unsupported tensor layout")

        channels = images.shape[1]
        if channels == 1: images = images.expand(-1, 3, -1, -1)
        elif channels == 4: images = images[:, :3, :, :]
        if colorOrder == "BGR": images = images[:, [2, 1, 0], :, :]

        if images.dtype == torch.uint8:
            images = images.to(torch.float32).div(255.0)

        elif images.is_floating_point():
            images = images.to(torch.float32)
            if self._strictValidation:                
                if not torch.isfinite(images).all().item():
                    raise ValueError("Input contains NaN or Inf")

                if images.min().item() < 0 or images.max().item() > 1:
                    raise ValueError("Floating-point input must be in [0,1]")

        else:
            raise TypeError(f"Unsupported dtype: {images.dtype}")

        _, _, originalH, originalW = images.shape

        scale = min(self._width / originalW, self._height / originalH)

        resizedW = round(originalW * scale)
        resizedH = round(originalH * scale)

        if (resizedH, resizedW) != (originalH, originalW):
            images = F.interpolate(
                images,
                size=(resizedH, resizedW),
                mode="bilinear",
                align_corners=False,
            )

        padW = self._width - resizedW
        padH = self._height - resizedH

        left = padW // 2
        right = padW - left
        top = padH // 2
        bottom = padH - top

        if padW or padH:
            images = F.pad(images, (left, right, top, bottom), mode="constant", value=self._fill)

        metadata = TransformMetadata(
            originalWidth=originalW, originalHeight=originalH,
            resizedWidth=resizedW, resizedHeight=resizedH,
            scale=scale, padLeft=left, padTop=top, padRight=right, padBottom=bottom
        )

        if images.shape[1:] != (3, self._height, self._width): raise RuntimeError("Invalid YOLO input shape")
        return images.contiguous(), [metadata] * images.shape[0]
