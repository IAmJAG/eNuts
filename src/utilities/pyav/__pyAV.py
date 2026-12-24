# ==================================================================================
from av import CodecContext, VideoCodecContext

# ==================================================================================
from pynvml import (
    NVMLError,
    nvmlDeviceGetCount,
    nvmlDeviceGetHandleByIndex,
    nvmlDeviceGetName,
    nvmlInit,
    nvmlShutdown,
)

# ==================================================================================
try:
    from av.codec.hwaccel import HWAccel, hwdevices_available
    C_HAS_HWACCEL = True

except ImportError:
    debug("WARNING: decodeToGpu=True requires a PyAV build with av.codec.hwaccel.HWAccel. ")
    HWAccel = None
    hwdevices_available = None
    C_HAS_HWACCEL = False
# ==================================================================================

# ==================================================================================
def getGPUDevices() -> list[str]:
    return list(hwdevices_available() or [])

def getCUDADevices() -> list[dict]:
    try:
        nvmlInit()

        return [
            {
                "index": i,
                "name": nvmlDeviceGetName(nvmlDeviceGetHandleByIndex(i)),
            }
            for i in range(nvmlDeviceGetCount())
        ]

    except NVMLError:
        return []

    finally:
        try:
            nvmlShutdown()
        except NVMLError:
            pass

# ==================================================================================
def createCodecContext(codecId: str, GPUReady: bool = True, GPUID: int = 0) -> VideoCodecContext:
    codec = (codecId or "h264").strip().lower() or "h264"

    if not GPUReady:
        return CodecContext.create(codec, "r")

    if not C_HAS_HWACCEL:
        warning(
            "Unable to create GPU Ready condec context."
            "GPU ready requires a PyAV build with av.codec.hwaccel.HWAccel. "
            "Upgrade PyAV or set decodeToGpu=False. "
            "Returning regular codec context."
        )
        return CodecContext.create(codec, "r")

    devices: list[str] = getGPUDevices()
    if "cuda" not in devices:
        warning(
            "Unable to create GPU Ready condec context."
            f"GPU ready needs FFmpeg/PyAV CUDA hwaccel; available={devices}. "
            "Rebuild FFmpeg with NVDEC/cuvid support or set decodeToGpu=False."            
            "Returning regular codec context."
        )
        return CodecContext.create(codec, "r")

    lHwaccel = HWAccel(
        device_type="cuda", device=GPUID,
        allow_software_fallback=False, is_hw_owned=True,
    )
    try:
        lCtx = CodecContext.create(codec, "r", hwaccel=lHwaccel)
    except OSError as exc:
        warning(
            "Unable to initialize GPU Ready codec context "
            f"(codec={codec}, GPUID={GPUID}): {exc}. "
            "Falling back to regular software codec context."
        )
        return CodecContext.create(codec, "r")
    lCtx.options = {"flags": "low_delay"}
    return lCtx
