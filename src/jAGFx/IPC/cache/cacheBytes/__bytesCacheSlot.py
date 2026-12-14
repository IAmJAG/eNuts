# ====================================================================================================
from multiprocessing.shared_memory import SharedMemory
from time import monotonic_ns

# ====================================================================================================
from ....types import eSharedMemoryState
from ....types.interface.communication.buffer import iSharedMemorySlot
from ..__cacheSlotBase import cacheSlotBase


# ====================================================================================================
class BytesCacheSlot(cacheSlotBase): 
    async def write(self, payload: bytes) -> iSharedMemorySlot:
        await super().write(payload)

        newLen: int = len(payload)
        newCap: int = max(newLen, self.capacity)

        self.length = newLen
        if newCap > self.capacity: self.capacity = newCap
        self.state = eSharedMemoryState.READY
        return self

    @property
    def name(self) -> str:
        return f"bytes_{super().name}"

    def read(self) -> bytes:
        name: str = self.name
        segment: SharedMemory = self._segment

        if segment is None:
            segment: SharedMemory = SharedMemory(name, create=False)

        length: int = self.length
        self._segment = segment

        return segment.buf[:length]
        