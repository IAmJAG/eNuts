# ====================================================================================================
from multiprocessing.shared_memory import SharedMemory

# ====================================================================================================
from numpy import ascontiguousarray, ndarray

# ====================================================================================================
from ..__cacheManagerBase import cacheManagerBase
from .__NDArrayCacheSlot import NDArrayCacheSlot


# ====================================================================================================
class NDArrayCacheManager(cacheManagerBase):
    async def write(self, payload: bytes):        
        return await super().write(payload)
    
    # async def _onPayloadUpdate(self, name: str, payload: ndarray):
    #     lSegment: SharedMemory = self._segments.get(name, None)
    #     if lSegment is None:
    #         raise IndexError(f"{name} not found! info and slot not sync.")

    #     lArray: ndarray = ascontiguousarray(payload)
    #     lArrLen: int = lArray.nbytes

    #     if lArrLen > lSegment.size:
    #         lSegment = self.reAllocate(name, lArrLen)

    #     try:
    #         lSegment.buf[:lArrLen] = lArray.tobytes(order="C")
    #         self._segments[name] = lSegment

    #     except Exception as ex:  # noqa: BLE001
    #         error("Failed segment assignment", ex)

    async def _onPayloadUpdate(self, name: str, payload: ndarray):
        lSegment: SharedMemory = self._segments.get(name, None)
        if lSegment is None:
            raise IndexError(f"{name} not found! info and slot not sync.")

        lArray: ndarray = ascontiguousarray(payload)
        lArrLen: int = lArray.nbytes

        if lArrLen > lSegment.size:
            lSegment = self.reAllocate(name, lArrLen)

        try:
            lSegment.buf[:lArrLen] = lArray.tobytes(order="C")
            self._segments[name] = lSegment

        except Exception as ex:  # noqa: BLE001
            error("Failed segment assignment", ex)

    def _getSlot(self, indexedName: str, capacity: int) -> NDArrayCacheSlot:
        return NDArrayCacheSlot(indexedName, capacity)
