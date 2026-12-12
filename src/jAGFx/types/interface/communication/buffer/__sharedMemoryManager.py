# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

from ..messages import iMessage

# ==================================================================================
from .__sharedMemorySlot import iSharedMemorySlot


# ==================================================================================
@runtime_checkable
class iSharedMemoryManager(Protocol):
    @property
    def clientId(self) -> str: ...
    @property
    def slots(self) -> dict[str, iSharedMemorySlot]: ...
    @property
    def totalCapacity(self) -> int: ...
    @property
    def slotCapacity(self) -> int: ...
    def read(self, name: str | None = None, latest: bool = True) -> bytes: ...
    def receive(self, message: iMessage): ...
    def destroy(self, name: str): ...