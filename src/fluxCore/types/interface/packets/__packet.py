# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable


# ==================================================================================
@runtime_checkable
class iPacket(Protocol):
    def __init__(self, data: bytes): ...
    @property
    def createdAt(self) -> float: ...    
    @property
    def createdAtNS(self) -> int: ...
    @property
    def payload(self) -> bytes: ...
    def toBytes() -> bytes: ...
    @classmethod
    def fromBytes(cls, data: bytes) -> iPacket: ...