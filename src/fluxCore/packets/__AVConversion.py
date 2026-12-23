# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from typing import Callable

# ====================================================================================================
from av import VideoFrame
from numpy import ndarray
from PIL.Image import Image, fromarray
from PySide6.QtGui import QImage
from torch import Tensor, from_dlpack, from_numpy

# ====================================================================================================
from ..types import DECODEFORMAT


# ====================================================================================================
def ToCUDATensor(frame: VideoFrame) -> Tensor:
    if _isHWFrame(frame):
        return _CPUFrameToCUDATensor(frame)
    return _GPUFrameToCUDATensor(frame)

def toNDArray(frame: VideoFrame) :
    rgbFrame: VideoFrame = frame.reformat(format="rgb24")
    return rgbFrame.to_ndarray()

def toPILImage(frame: VideoFrame) -> Image:
    ndArray: ndarray = toNDArray(frame)
    return fromarray(ndArray)

def toQImage(frame: VideoFrame) -> QImage:
    ndArray: ndarray = toNDArray(frame)
    height, width, _ = ndArray.shape
    return QImage(ndArray.data, width, height, ndArray.strides[0], QImage.Format.Format_RGB888).copy()

# ====================================================================================================
def _CPUFrameToCUDATensor(frame: VideoFrame) -> Tensor:        
    ndArray: ndarray = toNDArray(frame)
    tensor = from_numpy(ndArray).to("cuda", non_blocking=True)
    return tensor

# ====================================================================================================
def _GPUFrameToCUDATensor(frame: VideoFrame) -> Tensor:
    if frame.planes:
        plane0 = frame.planes[0]
        if hasattr(plane0, "__dlpack__"):
            tensor = from_dlpack(plane0)
            if not tensor.is_cuda: raise RuntimeError("DLPack plane is not on CUDA; refusing host tensor.")
            return tensor

    if hasattr(frame, "__dlpack__"):
        tensor = from_dlpack(frame)
        if not tensor.is_cuda: raise RuntimeError("DLPack frame is not on CUDA; refusing host tensor.")
        
        return tensor

    raise RuntimeError("HW frame has no DLPack export; cannot form CUDA tensor without a host copy.")

# ====================================================================================================
def _isHWFrame(frame: VideoFrame) -> bool:
    if not frame.planes:
        return False

    plane0 = frame.planes[0]
    if hasattr(plane0, "__dlpack_device__"):
        try:
            deviceType, _ = plane0.__dlpack_device__()
            return deviceType == 2  # kDLCUDA

        except Exception:
            return False

    return getattr(frame, "hw_frames_ctx", None) is not None

# ====================================================================================================
IMAGE_FORMAT_MAP: dict[type, Callable[[VideoFrame], DECODEFORMAT]] = {
    ndarray: toNDArray, Image: toPILImage, QImage: toQImage, Tensor: ToCUDATensor
}
# ====================================================================================================
