# ==================================================================================
from __future__ import annotations

# ==================================================================================
from fractions import Fraction
from struct import Struct
from typing import Optional, get_args, overload

# ==================================================================================
from av import Packet as AVPacket
from av import VideoCodecContext, VideoFrame
from numpy import ndarray
from torch import Tensor

# ==================================================================================
from jAGFx.workflow import workflow, workflowMethod
from utilities.pyav import createCodecContext, getCUDADevices

# ==================================================================================
from ..types import DECODEFORMAT
from ..types.interface.packets import iImagePacket
from .__AVConversion import IMAGE_FORMAT_MAP
from .__packet import Packet

# ==================================================================================
GPU_REGISTER: dict[int, int] = {cuda['index']: 0 for cuda in getCUDADevices()}
# ==================================================================================

# ==================================================================================
@workflow
class ImagePacket[T: DECODEFORMAT](iImagePacket[T], Packet):
    HEADER: Struct = Struct("!QqIB")
    FLAG_CONFIG: int = 0x01
    FLAG_KEYFRAME: int = 0x02    
    @overload
    def __init__(self): ...        

    def __init__(
        self, data: bytes | None = None, pts: int = 0, isConfig: bool = False, isKeyFrame: bool = False,
        codec: str = "h264"
    ):
        Packet.__init__(self, data)
        self._isKeyFrame: bool = isKeyFrame
        self._isConfig: bool = isConfig
        self._pts: int = pts
        self._decoder: Optional(VideoCodecContext) = None
        self._outType: Optional(type[T]) = None
        self._codec: str = codec or "h264"

    @staticmethod
    def _getGPUIndex() -> int:
        minUtilGPUIndex: int = 0
        minUtilGPU: int = 0
        for index, cnt in GPU_REGISTER.items():
            if minUtilGPU < cnt:
                minUtilGPUIndex = index

        return minUtilGPUIndex                

    @workflowMethod
    def _initializeDecoder(self):
        if self._decoder is not None: return        
        TType: type[T] = ndarray
        if hasattr(self, "__orig_class__"):
            args = get_args(self.__orig_class__)
            if args: TType = args[0]

        self._outType = TType

        GPUIndex: int = self._getGPUIndex()        
        codec: str = self._codec
        self._decoder = createCodecContext(
            codec,
            GPUReady=TType is Tensor,
            GPUID=GPUIndex
        )
        
    @property
    def isKeyFrame(self) -> bool:
        return self._isKeyFrame

    @isKeyFrame.setter
    def isKeyFrame(self, value: bool) -> None:
        self._isKeyFrame = value

    @property
    def isConfig(self) -> bool:
        return self._isConfig

    @isConfig.setter
    def isConfig(self, value: bool) -> None:
        self._isConfig = value

    @property
    def pts(self) -> int:
        return self._pts

    @pts.setter
    def pts(self, value: int) -> None:
        self._pts = value

    def decode(self) -> T:
        decoder: VideoCodecContext = self._decoder
        if decoder is None: raise RuntimeError("decoder is not initialized.")

        payload: bytes = self.payload
        if self.isConfig:
            decoder.extradata = payload
            return None

        packet: AVPacket = AVPacket(payload)
        packet.pts = self._pts
        packet.time_base = Fraction(1, 1_000_000_000)
        packet.is_keyframe = self._isKeyFrame

        vFrames: list[VideoFrame] = decoder.decode(packet)
        if not vFrames or len(vFrames) == 0: return None
        if len(vFrames) > 1: raise RuntimeError("decode() decoded more than one frame.")

        vFrame: VideoFrame = vFrames[0]
        self.width = vFrame.width
        self.height = vFrame.height

        TType: type[T] = self._outType
        if TType not in IMAGE_FORMAT_MAP:
            raise TypeError(f"Image type[{TType.__name__}] conversion not define.")

        return IMAGE_FORMAT_MAP[TType](vFrame)        

    def toBytes(self) -> bytes:
        flags = (self.FLAG_CONFIG if self._isConfig else 0) | (
            self.FLAG_KEYFRAME if self._isKeyFrame else 0
        )

        header = self.HEADER.pack(self._createdAt, self._pts, len(self._payload), flags)

        return header + self._payload
    
    def fromBytes(self, data: bytes) -> iImagePacket:
        createdAt, pts, payloadSize, flags = self.HEADER.unpack_from(data)
        
        offset = self.HEADER.size
        end = offset + payloadSize

        if end > len(data):
            raise ValueError("Incomplete image packet")

        self._createdAt = createdAt
        self._pts = pts  
        self._isConfig = bool(flags & self.FLAG_CONFIG)
        self._isKeyFrame = bool(flags & self.FLAG_KEYFRAME)
        self._payload = bytes(data[offset:end])
        return self
    