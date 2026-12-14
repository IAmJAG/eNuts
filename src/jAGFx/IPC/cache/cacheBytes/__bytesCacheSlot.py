# ====================================================================================================
from time import monotonic_ns

# ====================================================================================================
from ..__cacheSlotBase import cacheSlotBase


# ====================================================================================================
class BytesCacheSlot(cacheSlotBase): 
    def _update(self, payload: bytes) -> bytes:    
        length: int = len(payload)

        self.timestamp = monotonic_ns()
        self.capacity = max(length, self.capacity)
        self.length = length
        return payload

    @property
    def name(self) -> str:
        return f"bytes_{super().name}"
        