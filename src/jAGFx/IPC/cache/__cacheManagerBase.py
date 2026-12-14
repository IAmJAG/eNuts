# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from collections.abc import Callable
from multiprocessing.shared_memory import SharedMemory

# ====================================================================================================
from psutil import virtual_memory
from psutil._ntuples import svmem

# ====================================================================================================
from utilities import cap

# ====================================================================================================
from ...types import eSharedMemoryState
from ...types.interface.communication.buffer import (
    iSharedMemoryManager,
    iSharedMemorySlot,
)
from ...types.interface.communication.messages import iMessage
from ...workflow import workflow, workflowMethod
from .messages import SlotUpdated

# ====================================================================================================
MINIMUM_SLOTS: int = 3
MINIMUM_CAPACITY: int = 256 # bytes?

MAXIMUM_GROWTH_FACTOR: float = 0.3  # 30%
MINIMUM_GROWTH_FACTOR: float = 0.1  # 10%

MAXIMUM_GROWTH_CAP: int = 30
MINIMUM_GROWTH_CAP: int = 10

MAXIMUM_MEMORY_UTILIZATION_CAP: float = 0.9 # 90%
MINIMUM_MEMORY_UTILIZATION_CAP: float = 0.6 # 60%
# ====================================================================================================

# ====================================================================================================
@workflow
class cacheManagerBase(iSharedMemoryManager):
    def __init__(
        self, clientId: str, slots: int, capacity: int, growthFactor: float, maxGrowCap: int,
        maxMemoryUtilization: float, dispatcher: Callable[[iMessage], None]
    ) -> None:
        self._tempSlots: int = max(int(slots), MINIMUM_SLOTS)
        self._capacity: int = min(int(capacity), MINIMUM_CAPACITY)

        self._clientId = clientId
        self._namePrefix: str = clientId

        self._slots: dict[str, iSharedMemorySlot] = dict[str, iSharedMemorySlot]()
        self._segments: dict[str, SharedMemory] = dict[str, SharedMemory]()

        self.dispatch = dispatcher        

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

    async def dispatch(self, message: iMessage): ...

    #region [CONTRACT]
    @property
    def clientId(self) -> str: 
        return self._clientId

    @property
    def slots(self) -> dict[str, iSharedMemorySlot]:
        return self._slots

    @property
    def capacity(self) -> int:
        return self._capacity

    @capacity.setter
    def capacity(self, value: int):
        self._capacity = value
    
    async def write(self, payload: bytes):
        slot: iSharedMemorySlot = self._nextSlot()
        try:
            verbose("find next slot to write")            
            slot.state = eSharedMemoryState.WRITING

            prevTS: int = slot.timestamp
            verbose("writting to next slot")
            slot = await slot.write(payload)            
            slot.capacity = self.capacity
            
            verbose("slot updated")
            
            self.slots[slot.name] = slot            
            verbose(f"AFTER WRITE STATE: {slot.state.name}, {slot.timestamp > prevTS}")            
            return self.slots[slot.name]
        
        finally:            
            try:
                verbose("Send the updated slot info")
                slot.state = eSharedMemoryState.READING
                await self.dispatch(SlotUpdated(slot=slot, ownerId=self.clientId))

            except Exception as ex:
                error("Failed to dispatch slot update...", ex)

    def destroy(self, name: str):        
        slot: iSharedMemoryManager = self.slots.get(name, None)                
        if slot is None: return
        slot.destroy()

        segment: SharedMemory = self._segments.get(name, None)
        if segment is None: return 
        segment.close()
        segment.unlink()

    #endregion

    def __len__(self):
        return len(self.slots)

    async def _updateSize(self, name: str, payload: bytes) -> tuple[int, int]:         
        raise NotImplementedError()
        
    # region [MANAGER]
    async def _onPayloadUpdate(self, name: str, payload):
        segment: SharedMemory = self._segments.get(name, None)
        if segment is None:
            raise IndexError(f"{name} not found! info and slot not sync.")

        length, capacity = await self._updateSize(name, payload)
        segment: SharedMemory = self._segments.get(name, None)

        try:
            segment.buf[:length] = payload
            self._segments[name] = segment
            self.capacity = capacity

        except Exception as ex:  # noqa: BLE001
            error("Failed segment assignment", ex)

    def _findNextName(self) -> str | None:
        writable = (eSharedMemoryState.IDLE, eSharedMemoryState.READY)

        bestName: str | None = None
        bestTs: int | None = None  # None = no candidate yet

        for slot in self._slots.values():
            if slot.state not in writable: continue
            
            # Optional: take a free slot immediately
            if slot.state == eSharedMemoryState.IDLE:
                return slot.name

            ts = slot.timestamp
            if bestTs is None or ts < bestTs:
                bestTs = ts
                bestName = slot.name

        return bestName

    def _nextSlot(self) -> iSharedMemorySlot:
        nextName: str | None= self._findNextName()
        if nextName is None:
            if not self._grow(): raise RuntimeError("Buffer can't grow")            
            nextName = self._findNextName()

        return self._slots[nextName]

    def _grow(self) -> bool:
        try:
            factor: float = self._growthFactor
            maxGrowth: int = self._maxGrowCap
            maxMemUtil: float = self._maxMemoryUtilization

            count: int = len(self.slots)
            growCount: int = min(maxGrowth, max(count * factor, maxGrowth))

            newCount = count + growCount
            projUtil = newCount * self.capacity # protected utilization

            memInfo: svmem = virtual_memory()

            usedInPercent: float = memInfo.available / memInfo.total
            projInPercent: float = projUtil / memInfo.total        
            projTotalInPercent: float = projInPercent + usedInPercent

            if projTotalInPercent > maxMemUtil: return False

            self._tempSlots = newCount
            self._initializeSlots()
            return True
        
        except Exception as ex:  # noqa: BLE001
            error("Failed to grow!!!", ex)
            return False

    def _getSlot(self, name: str, capacity: int) -> iSharedMemorySlot:
        raise NotImplementedError()
    
    def _createSlot(self, index: int, capacity: int):
        indexedName: str = self._generateIndexedSlotName(index)
        slot: iSharedMemorySlot = self._getSlot(indexedName, capacity)
        name: str = slot.name        
        if name in self.slots: return 

        self.allocate(name=name, capacity=capacity)
        slot.subscribe("PAYLOAD_UPDATE", self._onPayloadUpdate)
        self._slots[name] = slot

    def reAllocate(self, name: str, capacity) -> SharedMemory:
        self.destroy(name=name)
        return self.allocate(name=name, capacity=capacity)

    def allocate(self, name: str, capacity: int) -> SharedMemory:
        self._segments[name] = None
        try:
            memory: SharedMemory = SharedMemory(name=name, create=True, size=capacity)
            self._segments[name] = memory
            return memory

        except FileExistsError as ex:
            raise Exception(f"Shared memory name collition: {name}", ex)

    @workflowMethod
    def _initializeSlots(self):
        capacity: int = self._capacity
        slots: int = self._tempSlots
        for index in range(slots): self._createSlot(index=index, capacity=capacity)
        del self._tempSlots

    def _generateIndexedSlotName(self, index):
        prefix: str = self._namePrefix
        return f"{prefix}_{index:02d}"
    #endregion