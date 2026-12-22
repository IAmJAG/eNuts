# ==================================================================================
# Aspect-ratio-preserving letterbox preprocessing and coordinate restoration.
#
# Model input target: 640 x 384 (width x height), per requirements.md section 3.
# Boxes produced by the detector are in the letterboxed model-input space; this
# module reverses the transform and normalizes against the original frame.
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from dataclasses import dataclass

# ==================================================================================
import torch

# ==================================================================================
import torch.nn.functional as F

# ==================================================================================
from torch import Tensor


# ==================================================================================
@dataclass(frozen=True)
class RestoreInfo:
    """Metadata needed to restore detector coordinates to the original frame.

    Attributes:
        originalWidth: width of the original input frame in pixels.
        originalHeight: height of the original input frame in pixels.
        scale: letterbox scale applied (min(targetW/W, targetH/H)).
        newWidth: resized width before padding (round(W * scale)).
        newHeight: resized height before padding (round(H * scale)).
        padX: horizontal padding offset (targetW - newW) / 2.
        padY: vertical padding offset (targetH - newH) / 2.
        targetWidth: model input width.
        targetHeight: model input height.
    """

    originalWidth: int
    originalHeight: int
    scale: float
    newWidth: int
    newHeight: int
    padX: float
    padY: float
    targetWidth: int
    targetHeight: int

# ==================================================================================
def letterboxResize(
    frame: Tensor,
    targetWidth: int,
    targetHeight: int,
) -> tuple[Tensor, RestoreInfo]:
    """Letterbox-resize a single CHW frame to the model input dimensions.

    Preserves aspect ratio by scaling to fit within the target and padding
    the remainder symmetrically.

    Args:
        frame: CHW float32 tensor in [0, 1], shape (C, H, W).
        targetWidth: model input width.
        targetHeight: model input height.

    Returns:
        (letterboxedTensor, RestoreInfo) where the tensor has shape
        (C, targetHeight, targetWidth).
    """
    if frame.dim() != 3:
        raise ValueError(
            f"Expected CHW tensor (3 dims), got {frame.dim()} dims"
        )
    _, origH, origW = frame.shape
    if origW <= 0 or origH <= 0:
        raise ValueError(
            f"Invalid spatial dimensions: W={origW}, H={origH}"
        )

    scale = min(targetWidth / origW, targetHeight / origH)
    newW = max(1, round(origW * scale))
    newH = max(1, round(origH * scale))

    # Resize: torch interpolate expects NCHW.
    resized = F.interpolate(
        frame.unsqueeze(0),
        size=(newH, newW),
        mode="bilinear",
        align_corners=False,
    ).squeeze(0)

    padX = (targetWidth - newW) / 2.0
    padY = (targetHeight - newH) / 2.0
    padLeft = int(round(padX))
    padTop = int(round(padY))
    padRight = targetWidth - newW - padLeft
    padBottom = targetHeight - newH - padTop

    letterboxed = F.pad(
        resized,
        (padLeft, padRight, padTop, padBottom),
        value=0.0,
    )

    restore = RestoreInfo(
        originalWidth=origW,
        originalHeight=origH,
        scale=scale,
        newWidth=newW,
        newHeight=newH,
        padX=padX,
        padY=padY,
        targetWidth=targetWidth,
        targetHeight=targetHeight,
    )
    return letterboxed, restore

# ==================================================================================
def restoreBoxes(
    boxes: Tensor,
    restore: RestoreInfo,
) -> Tensor:
    """Restore detector boxes from model-input space to normalized original-frame
    XYXY coordinates in [0, 1].

    Args:
        boxes: tensor of shape (N, 4) with XYXY coordinates in the
            letterboxed model-input space (pixels, 0..targetWidth /
            0..targetHeight).
        restore: RestoreInfo for the corresponding frame.

    Returns:
        tensor of shape (N, 4) with normalized XYXY coordinates in [0, 1]
        relative to the original frame.
    """
    if boxes.numel() == 0:
        return boxes.reshape(0, 4).clone()

    scale = restore.scale
    padX = restore.padX
    padY = restore.padY
    origW = float(restore.originalWidth)
    origH = float(restore.originalHeight)

    restored = boxes.clone()
    restored[:, 0] = (boxes[:, 0] - padX) / scale  # x1
    restored[:, 1] = (boxes[:, 1] - padY) / scale  # y1
    restored[:, 2] = (boxes[:, 2] - padX) / scale  # x2
    restored[:, 3] = (boxes[:, 3] - padY) / scale  # y2

    # Normalize against original frame dimensions.
    restored[:, 0] /= origW
    restored[:, 1] /= origH
    restored[:, 2] /= origW
    restored[:, 3] /= origH

    # Clip to valid normalized bounds.
    restored = restored.clamp(0.0, 1.0)

    # Ensure x1 <= x2 and y1 <= y2 (defensive against tiny numerical drift).
    restored = torch.stack(
        [
            torch.minimum(restored[:, 0], restored[:, 2]),
            torch.minimum(restored[:, 1], restored[:, 3]),
            torch.maximum(restored[:, 0], restored[:, 2]),
            torch.maximum(restored[:, 1], restored[:, 3]),
        ],
        dim=1,
    )
    return restored

# ==================================================================================
def preprocessBatch(
    frames: Tensor,
    targetWidth: int,
    targetHeight: int,
) -> tuple[Tensor, list[RestoreInfo]]:
    """Letterbox-preprocess a BCHW batch of frames.

    Each frame is letterboxed independently to (targetHeight, targetWidth),
    so frames with different original dimensions can share a batch (the model
    input is uniform). Returns the uniform model-input batch and one
    RestoreInfo per frame for coordinate restoration.

    Args:
        frames: BCHW float32 tensor in [0, 1], shape (B, C, H, W).
        targetWidth: model input width.
        targetHeight: model input height.

    Returns:
        (modelInputBatch, restoreInfos) where modelInputBatch has shape
        (B, C, targetHeight, targetWidth).
    """
    if frames.dim() != 4:
        raise ValueError(
            f"Expected BCHW tensor (4 dims), got {frames.dim()} dims"
        )
    batchSize = frames.shape[0]
    modelInputs: list[Tensor] = []
    restoreInfos: list[RestoreInfo] = []
    for i in range(batchSize):
        letterboxed, restore = letterboxResize(
            frames[i], targetWidth, targetHeight
        )
        modelInputs.append(letterboxed)
        restoreInfos.append(restore)
    modelInputBatch = torch.stack(modelInputs, dim=0)
    return modelInputBatch, restoreInfos
