# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing.shared_memory import SharedMemory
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
    def update(self, capacity: int, length: int) -> iSharedMemorySlot: ...
    def write(self, payload: bytes) -> None: ...
    def read(self) -> bytes: ...
    
    
