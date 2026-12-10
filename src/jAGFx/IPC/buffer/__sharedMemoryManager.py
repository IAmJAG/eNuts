# ==================================================================================
from multiprocessing.shared_memory import SharedMemory

# ==================================================================================
from psutil import virtual_memory
from psutil._ntuples import svmem

# ==================================================================================
from ...services import Subscription
from ...types import eSharedMemoryState
from ...types.interface.communication.buffer import (
    iSharedMemoryManager,
    iSharedMemorySlot,
)
from .__sharedMemorySlot import SharedMemorySlot


# ==================================================================================
class SharedMemoryManager(iSharedMemoryManager, Subscription):
    def __init__(
        self,  slots: int, capacity: int, growthFactor: float, 
        maxGrowCount: int, maxMemoryUtilization: float, namePrefix: str
    ) -> None:
        Subscription.__init__(self)
        slots = max(int(slots), 3) 
        capacity = max(int(capacity), 250)
        growthFactor = max(float(growthFactor), 0.1)
        maxGrowCount = max(int(maxGrowCount), 2)

        self._namePrefix: str = namePrefix
        self._capacity: int = capacity

        self._slots: dict[str, iSharedMemorySlot] = dict[str, iSharedMemorySlot]()
        self._memorySlots: dict[str, SharedMemory] = dict[str, SharedMemory]()
        
        try:
            for index in range(slots):
                name: str = self._generateSlotName(index)
                self.createSlot(name=name, capacity=capacity)

        except Exception:
            self.releaseAll()
            raise
        
        self._initialSlots: int = slots
        self._growthFactor: float = growthFactor
        self._maxGrowCount: int = maxGrowCount
        self._maxMemoryUtilization: float = maxMemoryUtilization

    @property
    def count(self) -> int:
        return len(self._slots)

    @property
    def slots(self) -> tuple[iSharedMemorySlot, ...]:
        return tuple(self._slots)

    @property
    def slotCapacity(self) -> int:
        return self._capacity

    def _generateSlotName(self, index):
        prefix: str = self._namePrefix
        return f"{prefix}_{index:2d}"        

    def createSlot(self, name: int, capacity: int  = 250, create: bool = True):
        if name in self._slots: raise IndexError(f"{name} already exist")

        self.allocate(name=name, capacity=capacity, create=create)
        slot: iSharedMemorySlot = SharedMemorySlot(name, capacity)
        slot.subscribe("PAYLOAD_UPDATE", self._onPayloadUpdate)
        self._slots[name] = slot        

    def _onPayloadUpdate(self, slot: iSharedMemorySlot, length: int, payload: bytes):        
        name: str = slot.name

        memory: SharedMemory = self._memorySlots.get(name, None)
        if memory is None:
            raise IndexError(f"{name} not found! info and slot not sync.")

        capacity: int = self._capacity
        newCap = max(length, capacity)

        if newCap > capacity:
            capacity = newCap
            # Release and re-allocate
            self.release(name)
            del memory
            memory = None            
            memory = self.allocate(name, capacity)

        memory.buf[:length] = payload
        self._slots[name] = slot.updateTimestamp()
        self._memorySlots[name] = memory        

    def reAllocate(self, name: str, capacity, create: bool = True) -> SharedMemory:
        self.release(name=name)
        return self.allocate(name=name, capacity=capacity, create=create)

    def allocate(self, name: str, capacity: int, create: bool = True) -> SharedMemory:
        memory: SharedMemory = SharedMemory(name=name, create=create, size=capacity)
        self._memorySlots[name] = memory
        return memory

    def release(self, name: str):
        memory: SharedMemory = self._memorySlots.pop(name, None)
        if memory is None: return
        memory.unlink()
        memory.close()
        del memory

    def write(self, payload: bytes):
        slot: iSharedMemorySlot = self.nextSlot()        
        slot.write(payload=payload)

    def _findNextName(self) -> str | None:
        oldest: int = 0
        name: str | None  = None
        slot: iSharedMemorySlot
        
        for slot in self._slots.values():                
            if oldest < slot.timestamp or slot.state in [eSharedMemoryState.IDLE, eSharedMemoryState.READY]:
                name = slot.name
                if slot.state == eSharedMemoryState.IDLE: break

        return name

    def nextSlot(self) -> iSharedMemorySlot:        
        oldest: str = self._findNextName()        
        slot: iSharedMemorySlot = self._slots.get(oldest, None)        
        if slot is None:
            if not self.grow(): raise RuntimeError("Buffer can't grow")
            oldest = self._findNextName()
            slot = self._slots[oldest]

        return slot
    
    def releaseAll(self) -> None:
        for slot in [_slot for _slot in self.slots]:
            self.release(slot.name)

    def grow(self) -> bool:
        factor: float = self._growthFactor
        maxGrowth: int = self._maxGrowCount        
        maxMemUtil: float = self._maxMemoryUtilization

        growCount: int = min(maxGrowth, max(self.count * factor, maxGrowth))

        newCount = self.count + growCount
        projectedUtilization = newCount * self.slotCapacity

        memInfo: svmem = virtual_memory()

        usedInPercent: float = memInfo.available / memInfo.total
        projectedInPercent: float = projectedUtilization / memInfo.total

        if usedInPercent + projectedInPercent > maxMemUtil:
            return False

        try:
            slots: list[str] = [slot.name for slot in self.slots]
            capacity: int = self.slotCapacity
            for index in range(newCount):                
                name: str = self._generateSlotName(index)
                if name not in slots:
                    self.createSlot(name, capacity)
            return True
        
        except Exception:
            raise