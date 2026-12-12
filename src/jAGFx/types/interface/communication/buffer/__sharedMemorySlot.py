# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from .... import eSharedMemoryState
from ...serializer import iSerializable
from ...services import iSubscription


# ==================================================================================
@runtime_checkable
class iSharedMemorySlot(iSubscription, iSerializable, Protocol):
    @property
    def capacity(self) -> int: ...
    @property
    def timestamp(self) -> int: ...
    @property
    def name(self) -> str: ...
    @property
    def state(self) -> eSharedMemoryState: ...    
    @property
    def length(self) -> int: ...

    def write(self, payload: bytes) -> iSharedMemorySlot: ...
    def read(self) -> bytes: ...
