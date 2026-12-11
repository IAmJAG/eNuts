# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from .__sharedMemorySlot import iSharedMemorySlot


# ==================================================================================
@runtime_checkable
class iSharedMemoryProxy(Protocol): ...
    