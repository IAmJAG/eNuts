# ==================================================================================
from __future__ import annotations

# ==================================================================================
from time import monotonic_ns

# ==================================================================================
from utilities import fromNanoSeconds

# ==================================================================================
from ..types import eTimeDeltaFormat
from ..types.interface.packets import iPacket


# ==================================================================================
class Packet(iPacket):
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
