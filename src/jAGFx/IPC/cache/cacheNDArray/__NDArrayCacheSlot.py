# ====================================================================================================
from time import monotonic_ns

# ====================================================================================================
from numpy import ascontiguousarray, ndarray

# ====================================================================================================
from ..__cacheSlotBase import cacheSlotBase


# ====================================================================================================
class NDArrayCacheSlot(cacheSlotBase): 
    def _update(self, payload: ndarray) -> memoryview:
        payload = ascontiguousarray(payload)
        payloadView: memoryview = memoryview(payload).cast("B")

        length: int = payloadView.nbytes

        self.timestamp = monotonic_ns()
        self.capacity = max(length, self.capacity)
        self.length = length

        return payloadView

    @property
    def name(self) -> str:
        return f"ndarray_{super().name}"