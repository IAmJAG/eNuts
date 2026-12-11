# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing.shared_memory import SharedMemory
from time import monotonic_ns

# ==================================================================================
from ...serializer import Serializable
from ...services import Subscription
from ...types import eSharedMemoryState
from ...types.interface.communication.buffer import iSharedMemorySlot


# ==================================================================================
class SharedMemorySlot(iSharedMemorySlot, Subscription, Serializable):
    def __init__(self, name: str = "", capacity: int = 0) -> None:  
        Subscription.__init__(self)      
        Serializable.__init__(self)      
        self._state: eSharedMemoryState = eSharedMemoryState.IDLE        
        
        self._length = 0
        self._name = name

        self._timestamp: int = monotonic_ns()
        self._capacity = capacity
        self.Properties.extend(["capacity", "timestamp", "name", "state", "length"])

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

    @state.setter
    def state(self, value: eSharedMemoryState):
        self._state = value
    
    @property
    def length(self) -> int:
        return self._length

    @length.setter
    def length(self, value: int):
        self._length = value
    
    def update(self, capacity: int, length: int) -> iSharedMemorySlot:
        self._timestamp = monotonic_ns()
        self._capacity = capacity
        self._length = length
        return self

    def write(self, payload: bytes) -> None:
        self.raiseEvent("PAYLOAD_UPDATE", self,payload)       

    def read(self) -> bytes:
        memory: SharedMemory = SharedMemory(self.name, create=False)
        length: int = self.length
        return memory.buf[:length]
        
    
