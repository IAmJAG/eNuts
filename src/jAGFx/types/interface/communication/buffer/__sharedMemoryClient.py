# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from .__sharedMemoryManager import iSharedMemoryManager
from .__sharedMemorySlot import iSharedMemorySlot


# ==================================================================================
@runtime_checkable
class iSharedMemoryClient(iSharedMemoryManager, Protocol):    
    def write(self, payload: bytes) -> iSharedMemorySlot: ...
