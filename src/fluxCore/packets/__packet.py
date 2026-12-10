# ==================================================================================
from __future__ import annotations

# ==================================================================================
from struct import Struct
from time import monotonic_ns

# ==================================================================================
from utilities import fromNanoSeconds

# ==================================================================================
from ..types import eTimeDeltaFormat
from ..types.interface.packets import iPacket


# ==================================================================================
class Packet(iPacket):
    HEADER: Struct = Struct("!QI")

    def __init__(self, data: bytes):
        self._createdAt: int = monotonic_ns()
        self._payload: bytes = data

    @property
    def createdAt(self) -> float:
        return fromNanoSeconds(self._createdAt, eTimeDeltaFormat.NANOSECONDS)

    @property
    def createdAtNS(self) -> int:
        return self._createdAt

    @property
    def payload(self) -> bytes:
        return self._payload

    def toBytes(self) -> bytes:
        header = self.HEADER.pack(self._createdAt, len(self._payload))
        return header + self._payload

    @classmethod
    def fromBytes(cls, data: bytes) -> "Packet":
        createdAt, payloadSize = cls.HEADER.unpack_from(data)

        offset = cls.HEADER.size
        payload = data[offset : offset + payloadSize]

        if len(payload) != payloadSize:
            raise ValueError("Incomplete packet payload")

        packet = cls.__new__(cls)
        packet._createdAt = createdAt
        packet._payload = payload

        return packet
