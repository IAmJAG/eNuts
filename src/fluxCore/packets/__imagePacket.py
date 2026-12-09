# ==================================================================================
from __future__ import annotations

# ==================================================================================
from av import CodecContext

# ==================================================================================
from ..types import DECODEFORMAT
from ..types.interface.packets import iImagePacket
from .__packet import Packet


# ==================================================================================
class ImagePacket[T: DECODEFORMAT](iImagePacket[T], Packet):
    def __init__(self, data: bytes, pts: int, isConfig: bool, isKeyFrame: bool):
        Packet.__init__(self, data)
        self._isKeyFrame: bool = isKeyFrame
        self._isConfig: bool = isConfig
        self._pts: int = pts
        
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

    def decode(self, decoder: CodecContext) -> T:
        raise NotImplementedError("Image Packet decoder not implemented yet")
    