# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from multiprocessing.shared_memory import SharedMemory
from typing import Callable

# ==================================================================================
from ...types.interface.communication.buffer import (
    iSharedMemoryManager,
    iSharedMemorySlot,
)
from ...types.interface.communication.messages import iMessage

# ==================================================================================
MINIMUM_SLOTS: int = 3
MINIMUM_CAPACITY: int = 250
# ==================================================================================

# ==================================================================================
class SharedMemoryManager(iSharedMemoryManager):
    def __init__(
        self, clientId: str, slots: int, capacity: int,
        dispatcher: Callable[[iMessage], None]
    ) -> None:
        slots = max(int(slots), MINIMUM_SLOTS)
        capacity = max(int(capacity), MINIMUM_CAPACITY)

        self._clientId = clientId
        self._namePrefix: str = clientId
        self._capacity: int = capacity
        self.dispatch = dispatcher

        self._slots: dict[str, iSharedMemorySlot] = dict[str, iSharedMemorySlot]()
        self._segments: dict[str, SharedMemory] = dict[str, SharedMemory]()
        self._tempSlots: int = slots
    
    async def dispatch(self, message: iMessage): ...

    @property
    def clientId(self) -> str: 
        self._clientId

    @property
    def slots(self) -> dict[str, iSharedMemorySlot]:
        return self._slots

    @property
    def slotCapacity(self) -> int:
        return self._capacity

    @property
    def totalCapacity(self) -> int:
        return self.slotCapacity * len(self.slots)

    def receive(self, message: iMessage) -> bool: 
        ...
    
    def read(self, name: str | None = None, latest: bool = True) -> bytes: ...
    def destroy(self, name: str): ...
        
