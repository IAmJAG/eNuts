# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Any, Protocol, runtime_checkable

# ==================================================================================
from ..messages import iMessage
from .__sharedMemorySlot import iSharedMemorySlot


# ==================================================================================
@runtime_checkable
class iSharedMemoryManager(Protocol):
    @property
    def clientId(self) -> str: ...
    @property
    def totalCapacity(self) -> int: ...
    @property
    def slotCapacity(self) -> int: ...
    @property
    def slots(self) -> dict[str, iSharedMemorySlot]: ...    

    def write(self, name: str, payload: bytes): ...
    
    def destroy(self, name: str): ...
    
    def receive(self, message: iMessage): ...
