# ==================================================================================
from multiprocessing.shared_memory import SharedMemory
from uuid import uuid4

# ==================================================================================
from psutil import virtual_memory
from psutil._ntuples import svmem

# ==================================================================================
from ...types.interface.buffer import iSharedMemorySlot
from .__sharedMemorySlot import SharedMemorySlot


# ==================================================================================
class SharedMemoryManager:
    def __init__(
        self,  slots: int, capacity: int, growthFactor: float, 
        maxGrowCount: int, maxMemoryUtilization: float, namePrefix: str
    ) -> None:        
        slots = max(int(slots), 3) 
        capacity = max(int(capacity), 250)
        growthFactor = max(float(growthFactor), 0.1)
        maxGrowCount = max(int(maxGrowCount), 2)

        self._namePrefix: str = namePrefix
        self._capacity: int = capacity

        self._slots: list[iSharedMemorySlot] = list[iSharedMemorySlot]()
        self._writeSlots: list[str] = list[str]()
        
        try:
            for index in range(slots):
                self._createSlot(index)

        except Exception:
            self.Unlink()
            raise
        
        self._initialSlots: int = slots
        self._growthFactor: float = growthFactor
        self._maxGrowCount: int = maxGrowCount
        self._maxMemoryUtilization: float = maxMemoryUtilization

    def _generateSlotName(self, index):
        prefix: str = self._namePrefix
        return f"{prefix}_{index:2d}"

    def _createSlot(self, index: int):    
        capacity: int = self._capacity
        name: str = self._generateSlotName(index)
        slot: iSharedMemorySlot = SharedMemorySlot(name, capacity)

        self._slots.append(slot)                                
        self._writeSlots.append(name)

    @property
    def slots(self) -> tuple[iSharedMemorySlot, ...]:
        return tuple(self._slots)
    
    @property
    def totalCapacity(self) -> int:
        return sum(slot.capacity for slot in self._slots)

    @property
    def count(self) -> int:
        return len(self._slots)

    @property
    def slotCapacity(self) -> int:
        return self._capacity

    def nextSlot(self) -> iSharedMemorySlot:       
        writePosition: int = self._writePosition        
        slot = self._slots[self._writePosition]        
        self._writePosition = (writePosition + 1) % len(self._slots)
        return slot
    
    def close(self) -> None:
        for slot in [_slot for _slot in self.slots if not _slot.isClosed]:
            slot.close()

    def unlink(self) -> None:
        for slot in [_slot for _slot in self.slots]:
            slot.unlink()

    def grow(self) -> bool:
        factor: float = self._growthFactor
        maxGrowth: int = self._maxGrowCount        
        maxMemUtil: float = self._maxMemoryUtilization

        growCount: int = min(maxGrowth, self.count * factor)

        newCount = self.count + growCount
        projectedUtilization = newCount * self.slotCapacity

        memInfo: svmem = virtual_memory()

        usedInPercent: float = memInfo.total / memInfo.available
        projectedInPercent: float = memInfo.total / projectedUtilization

        if usedInPercent + projectedInPercent > maxMemUtil:
            return False

        try:
            slots: list[str] = [slot.name for slot in self.slots]
            for index in range(newCount):
                name: str = self._generateSlotName(index)
                if name not in slots:
                    self._createSlot(index)

        except Exception:
            raise

        return True
