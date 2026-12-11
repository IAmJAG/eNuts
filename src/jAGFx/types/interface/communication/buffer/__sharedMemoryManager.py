# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from .__sharedMemorySlot import iSharedMemorySlot


# ==================================================================================
@runtime_checkable
class iSharedMemoryManager(Protocol):
    @property
    def slots(self) -> dict[str, iSharedMemorySlot]: ...
    @property
    def totalCapacity(self) -> int: ...
    @property
    def slotCapacity(self) -> int: ...

    def read(self, name: str | None = None, latest: bool = True) -> bytes: ...

    # usually used from client write to get the idle or oldest slot
    # usually used from read to get the latest, if latest is true, oldest if the latest is false
    def nextSlot(self) -> iSharedMemorySlot: ... 
    