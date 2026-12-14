# ====================================================================================================
from multiprocessing.shared_memory import SharedMemory

# ====================================================================================================
from ..__cacheManagerBase import cacheManagerBase
from .__bytesCacheSlot import BytesCacheSlot


# ====================================================================================================
class BytesCacheManager(cacheManagerBase):
    async def write(self, payload: bytes):        
        return await super().write(payload)

    async def _onPayloadUpdate(self, name: str, payload: bytes):
        segment: SharedMemory = self._segments.get(name, None)
        if segment is None:
            raise IndexError(f"{name} not found! info and slot not sync.")        

        length: int = len(payload)
        newCap: int = max(length, self.capacity)

        if newCap > segment.size:
            self.destroy(name)
            self.reAllocate(name, newCap)
            segment = self._segments.get(name, None)

        try:
            segment.buf[:length] = payload
            self._segments[name] = segment

        except Exception as ex:  # noqa: BLE001
            error("Failed segment assignment", ex)

    def _getSlot(self, indexedName: str, capacity: int) -> BytesCacheSlot:
        return BytesCacheSlot(indexedName, capacity)