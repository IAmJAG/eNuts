
# ====================================================================================================
from multiprocessing.shared_memory import SharedMemory
from time import monotonic_ns

# ====================================================================================================
from numpy import ascontiguousarray, ndarray

# ====================================================================================================
from ....types import eSharedMemoryState
from ....types.interface.communication.buffer import iSharedMemorySlot
from ..__cacheSlotBase import cacheSlotBase


# ====================================================================================================
class NDArrayCacheSlot(cacheSlotBase):    
    async def write(self, payload: ndarray) -> iSharedMemorySlot:
        newLen: int = payload.nbytes
        newCap: int = max(newLen, self.capacity)
        self.length = newLen
        if newCap > self.capacity:
            self.destroy()
            self.capacity = newCap

        await super().write(payload)
        self.state = eSharedMemoryState.READY

    @property
    def name(self) -> str:
        return f"ndarray_{super().name}"

    def read(self) -> bytes:
        name: str = self.name
        segment: SharedMemory = self._segment

        if segment is None:
            segment: SharedMemory = SharedMemory(name, create=False)

        length: int = self.length
        self._segment = segment

        return segment.buf[:length]
