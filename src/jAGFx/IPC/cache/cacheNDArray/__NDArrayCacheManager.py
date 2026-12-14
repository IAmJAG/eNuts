# ====================================================================================================
from multiprocessing.shared_memory import SharedMemory

# ====================================================================================================
from numpy import ascontiguousarray, ndarray

# ====================================================================================================
from ..__cacheManagerBase import cacheManagerBase
from .__NDArrayCacheSlot import NDArrayCacheSlot


# ====================================================================================================
class NDArrayCacheManager(cacheManagerBase):
    async def _onPayloadUpdate(self, name: str, payload: ndarray):        
        segment: SharedMemory = self._segments.get(name, None)
        if segment is None:
            raise IndexError(f"{name} not found! info and slot not sync.")
        
        arr = ascontiguousarray(payload)
        arrLen: int = arr.nbytes
        
        newCap: int = max(self.capacity, arrLen)
        if newCap < arr.nbytes:
            self.destroy(name)               
            self.reAllocate(name, newCap)
            segment = self._segments.get(name, None)

        try:
            segment.buf[:arrLen] = arr.tobytes(order="C")
            self._segments[name] = segment

        except Exception as ex:  # noqa: BLE001
            error("Failed segment assignment", ex)

    def _getSlot(self, indexedName: str, capacity: int) -> NDArrayCacheSlot:
        return NDArrayCacheSlot(indexedName, capacity)