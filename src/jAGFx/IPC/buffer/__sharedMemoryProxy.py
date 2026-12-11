# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from multiprocessing.shared_memory import SharedMemory
from typing import Callable

# ==================================================================================
from psutil import virtual_memory
from psutil._ntuples import svmem

# ==================================================================================
from ...types import eSharedMemoryState
from ...types.interface.communication.buffer import (
    iSharedMemoryProxy,
    iSharedMemorySlot,
)
from ...types.interface.communication.messages import iMessage
from ...workflow import workflow, workflowMethod
from .__sharedMemoryManager import SharedMemoryManager
from .__sharedMemorySlot import SharedMemorySlot
from .messages import DestroySlot, SlotCreated, SlotStateChanged, SlotUpdated

# ==================================================================================
MAXIMUM_GROWTH_FACTOR: float = 0.3  # 30%
MINIMUM_GROWTH_FACTOR: float = 0.1  # 10%
MAXIMUM_GROWTH_CAP: int = 30
MINIMUM_GROWTH_CAP: int = 10

MAXIMUM_MEMORY_UTILIZATION_CAP: float = 0.9 # 90%
MINIMUM_MEMORY_UTILIZATION_CAP: float = 0.6 # 60%
# ==================================================================================

# ==================================================================================
class iSharedMemoryProxy(iSharedMemoryProxy, SharedMemoryManager): 
    def __init__(
            self, namePrefix: str, slots: int, capacity: int,
            dispatcher: Callable[[iMessage], None]
        ) -> None:
        super().__init__(namePrefix, slots, capacity, dispatcher)