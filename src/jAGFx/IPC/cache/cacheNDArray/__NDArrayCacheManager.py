# ====================================================================================================
from multiprocessing.shared_memory import SharedMemory

from numpy import ndarray

# ====================================================================================================
from ..__cacheManagerBase import cacheManagerBase
from .__NDArrayCacheSlot import NDArrayCacheSlot


# ====================================================================================================
class NDArrayCacheManager(cacheManagerBase):
    async def write(self, payload: ndarray):
        return await super().write(payload)
    
    async def _updateSize(self, name: str, payload: memoryview) -> tuple[int, int]:         
        segment: SharedMemory = self._segments.get(name, None)
        if segment is None:
            raise Exception(f"Shared Memory {name} not found")
        
        length: int = payload.nbytes
        capacity: int = max(length, self.capacity)
        
        if capacity > segment.size:
            debug(
                "Payload is larger than the slot capacity, reallocating memory: \n"
                f"\tCurrent allocated size: {segment.size}\n"
                f"\tPayload size: {length}"
            )
            segment = self.reAllocate(name, int(capacity * 1.1))

        return length, capacity

    def _getSlot(self, indexedName: str, capacity: int) -> NDArrayCacheSlot:
        return NDArrayCacheSlot(indexedName, capacity)