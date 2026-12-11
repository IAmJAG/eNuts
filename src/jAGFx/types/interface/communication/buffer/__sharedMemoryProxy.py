# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from .__sharedMemoryManager import iSharedMemoryManager


# ==================================================================================
@runtime_checkable
class iSharedMemoryProxy(iSharedMemoryManager, Protocol): ...
    