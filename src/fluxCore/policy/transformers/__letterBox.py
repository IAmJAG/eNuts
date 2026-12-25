# ====================================================================================================
import torch
import torch.nn.functional as F


# ====================================================================================================
def letterBox(images: torch.Tensor, targetWidth: int = 640, targetHeight: int = 384, fill: float = 114) -> torch.Tensor:
    # Accept a single unbatched 3D image (HxWxC) and promote to a batch of one
    # so callers do not need to manage the batch dimension themselves.
    if images.ndim == 3:
        images = images.unsqueeze(0)

    _, _, originalH, originalW = images.shape

    scale = min(targetWidth / originalW, targetHeight / originalH)
    resizedW = round(originalW * scale)
    resizedH = round(originalH * scale)

    images = F.interpolate( images.float(), size=(resizedH, resizedW), mode="bilinear", align_corners=False)

    padW = targetWidth - resizedW
    padH = targetHeight - resizedH

    left = padW // 2
    right = padW - left
    top = padH // 2
    bottom = padH - top

    images = F.pad(images, (left, right, top, bottom), mode="constant", value=fill)
    return images.div_(255.0)
