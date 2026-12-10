# ==================================================================================
from __future__ import annotations

# ==================================================================================
from struct import Struct

# ==================================================================================
from av import CodecContext

# ==================================================================================
from ..types import DECODEFORMAT
from ..types.interface.packets import iImagePacket
from .__packet import Packet


# ==================================================================================
class ImagePacket[T: DECODEFORMAT](iImagePacket[T], Packet):
    HEADER: Struct = Struct("!QqIB")
    FLAG_CONFIG: int = 0x01
    FLAG_KEYFRAME: int = 0x02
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

    def toBytes(self) -> bytes:
        flags = (self.FLAG_CONFIG if self._isConfig else 0) | (
            self.FLAG_KEYFRAME if self._isKeyFrame else 0
        )

        header = self.HEADER.pack(self._createdAt, self._pts, len(self._payload), flags)

        return header + self._payload

    @classmethod
    def fromBytes(cls, data: bytes) -> iImagePacket:
        createdAt, pts, payloadSize, flags = cls.HEADER.unpack_from(data)

        offset = cls.HEADER.size
        end = offset + payloadSize

        if end > len(data):
            raise ValueError("Incomplete image packet")

        packet = cls.__new__(cls)

        packet._createdAt = createdAt
        packet._pts = pts
        packet._isConfig = bool(flags & cls.FLAG_CONFIG)
        packet._isKeyFrame = bool(flags & cls.FLAG_KEYFRAME)
        packet._payload = bytes(data[offset:end])

        return packet
    