# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing.shared_memory import SharedMemory

# ==================================================================================
from ...types import eSharedMemoryState
from ...types.interface.buffer import iSharedMemorySlot


# ==================================================================================
class SharedMemorySlot(iSharedMemorySlot):
    def __init__(self, name: str, capacity: int) -> None:        
        self._state: eSharedMemoryState = eSharedMemoryState.IDLE
        self._memory: SharedMemory = SharedMemory(name=name, create=True, size=capacity)
        self._capacity = capacity
        self._length = 0        

    @property
    def name(self) -> str:
        return self._memory.name   

    @property
    def allocation(self) -> SharedMemory:
        return self._memory

    @property
    def state(self) -> eSharedMemoryState:
        return self._state
    
    @property
    def isClosed(self) -> bool:
        return self._memory is None
    
    def write(self, payload: bytes) -> None:
        if len(payload) > self.capacity:
            raise ValueError("Payload exceeds allocation capacity")

        lenght: int = len(payload)
        self._memory.buf[:lenght] = payload
        self.length = lenght

    def read(self) -> bytes:
        return bytes(self._memory.buf[: self.length])

    def resize(self, newCapacity: int) -> None:
        if newCapacity <= 0: raise ValueError("Capacity must be positive")

        memory: SharedMemory = self._memory
        name: str = memory.name

        memory.unlink()  # remove the name
        memory.close()   # close memory handle       

        memory = SharedMemory(name=name, create=True, size=newCapacity)

        self._memory = memory
        self.capacity = newCapacity

    def close(self) -> None:
        self._memory.close()
        self._memory = None

    def unlink(self) -> None:
        if self._memory is not None:
            self._memory.unlink()
            self.close()
