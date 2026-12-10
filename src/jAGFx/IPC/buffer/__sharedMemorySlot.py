# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing.shared_memory import SharedMemory
from time import monotonic_ns

# ==================================================================================
from ...services import Subscription
from ...types import eSharedMemoryState
from ...types.interface.communication.buffer import iSharedMemorySlot


# ==================================================================================
class SharedMemorySlot(iSharedMemorySlot, Subscription):
    def __init__(self, name: str, capacity: int) -> None:  
        super().__init__()      
        self._state: eSharedMemoryState = eSharedMemoryState.IDLE        
        
        self._length = 0
        self._name = name

        self._timestamp: int = monotonic_ns()
        self._capacity = capacity

    @property
    def capacity(self) -> int: 
        return self._capacity 

    @capacity.setter
    def capacity(self, value: int):
        self._capacity = value

    @property
    def timestamp(self) -> int: 
        return self._timestamp

    @property
    def name(self) -> str:
        return self._name

    @property
    def state(self) -> eSharedMemoryState:
        return self._state
    
    @property
    def length(self) -> int:
        return self._length

    def updateTimestamp(self) -> iSharedMemorySlot:
        self._timestamp = monotonic_ns()
        return self

    def write(self, payload: bytes) -> None:
        lenght: int = len(payload)
        self._length = lenght
        self.raiseEvent("PAYLOAD_UPDATE", self, lenght, payload)

    def read(self) -> bytes:
        memory: SharedMemory = SharedMemory(self.name, create=False)
        length: int = self.length
        return memory.buf[:length]
        
    
