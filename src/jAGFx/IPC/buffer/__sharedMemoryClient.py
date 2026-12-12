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
from utilities import cap

# ==================================================================================
from ...types import eSharedMemoryState
from ...types.interface.communication.buffer import (
    iSharedMemoryClient,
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
@workflow
class SharedMemoryClient(iSharedMemoryClient, SharedMemoryManager):
    def __init__(
        self, clientId: str, slots: int, capacity: int, growthFactor: float,
        maxGrowCap: int, maxMemoryUtilization: float, 
        dispatcher: Callable[[iMessage], None]
    ) -> None:
        super().__init__(clientId, slots, capacity, dispatcher)
        growthFactor: float = cap(MAXIMUM_GROWTH_FACTOR, MINIMUM_GROWTH_FACTOR, growthFactor)
        maxGrowCap: int = cap(MAXIMUM_GROWTH_CAP, MINIMUM_GROWTH_CAP, maxGrowCap)
        maxMemoryUtilization: float = cap(
            MAXIMUM_MEMORY_UTILIZATION_CAP,
            MINIMUM_MEMORY_UTILIZATION_CAP,
            maxMemoryUtilization,
        )

        self._growthFactor: float = growthFactor
        self._maxGrowCap: int = maxGrowCap
        self._maxMemoryUtilization: float = maxMemoryUtilization

    def write(self, payload: bytes) -> iSharedMemorySlot:            
        try:            
            slot: iSharedMemorySlot = self._nextSlot()
            slot = slot.write(payload)
            return slot
        
        finally:            
            createTask(self.dispatch(SlotUpdated(slot)))

    def _onPayloadUpdate(self, name: str, payload):
        segment: SharedMemory = self._segments.get(name, None)
        if segment is None:
            raise IndexError(f"{name} not found! info and slot not sync.")

        capacity: int = self.capacity
        length: int = len(payload)
        newCap: int = max(length, capacity)

        if newCap > capacity:
            capacity = newCap
            segment = self.reAllocate(name, capacity)

        segment.buf[:length] = payload
        self._segments[name] = segment
        self.state = eSharedMemoryState.READING
        self.capacity = capacity

    def _findNextName(self) -> str | None:
        name: str | None  = None        
        oldestTS: int = 0
        ableForWriting: list[str] = [
            eSharedMemoryState.IDLE,
            eSharedMemoryState.READY
        ]

        for slot in self._slots.values():
            isAbleForWriting: bool = slot.state in ableForWriting
            if oldestTS < slot.timestamp or isAbleForWriting:
                name = slot.name
                if slot.state == eSharedMemoryState.IDLE: break

        return name

    def _nextSlot(self) -> iSharedMemorySlot:
        oldestName: str | None= self._findNextName()
        if oldestName is None:
            if not self._grow():
                raise RuntimeError("Buffer can't grow")
            oldestName = self._findNextName()

        return self._slots[oldestName]

    def _grow(self) -> bool:
        factor: float = self._growthFactor
        maxGrowth: int = self._maxGrowCap
        maxMemUtil: float = self._maxMemoryUtilization

        count: int = len(self.slots)
        growCount: int = min(maxGrowth, max(count * factor, maxGrowth))

        newCount = count + growCount
        projUtil = newCount * self.slotCapacity # protected utilization

        memInfo: svmem = virtual_memory()

        usedInPercent: float = memInfo.available / memInfo.total
        projInPercent: float = projUtil / memInfo.total        
        projTotalInPercent: float = projInPercent + usedInPercent

        if projTotalInPercent > maxMemUtil: return False

        self._tempSlots = newCount
        self._initializeSlots()

    @workflowMethod
    def _initializeSlots(self):
        capacity: int = self._capacity
        slots: int = self._tempSlots
        for index in range(slots):
            name: str = self._generateSlotName(index)
            self._createSlot(name=name, capacity=capacity)
            
        del self._tempSlots

    def _createSlot(self, name: int, capacity: int):
        if name in self._slots:
            warning(f"{name} already exist")
            return 

        self.allocate(name=name, capacity=capacity)
        slot: iSharedMemorySlot = SharedMemorySlot(name, capacity)
        slot.subscribe("PAYLOAD_UPDATE", self._onPayloadUpdate)
        self._slots[name] = slot

    def reAllocate(self, name: str, capacity) -> SharedMemory:
        self.destroy(name=name)
        return self.allocate(name=name, capacity=capacity)

    def allocate(self, name: str, capacity: int) -> SharedMemory:        
        memory: SharedMemory = SharedMemory(name=name, create=True, size=capacity)
        self._segments[name] = memory
        return memory

    def _generateSlotName(self, index):
        prefix: str = self._namePrefix
        return f"{prefix}_{index:02d}"

    def destroy(self, name: str):
        segment: SharedMemory = self._segments.get(name, None)
        if segment is None: return
        segment.close()
        segment.unlink()