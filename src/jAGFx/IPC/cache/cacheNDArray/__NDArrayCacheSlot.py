# ====================================================================================================
from math import prod
from multiprocessing.shared_memory import SharedMemory

# ====================================================================================================
from numpy import ascontiguousarray, ndarray
from numpy.lib.format import descr_to_dtype, dtype_to_descr

# ====================================================================================================
from ....types import eSharedMemoryState
from ....types.interface.communication.buffer import iSharedMemorySlot
from ..__cacheSlotBase import cacheSlotBase


# ====================================================================================================
class NDArrayCacheSlot(cacheSlotBase):
    def __init__(self, name: str = "", capacity: int = 0) -> None:
        super().__init__(name, capacity)
        self._shape: tuple[int, ...] | None = None
        self._dtype: str | list | None = None
        self.Properties.extend(["shape", "dtype"])

    async def write(self, payload: ndarray) -> iSharedMemorySlot:
        payload: ndarray = ascontiguousarray(payload)
        self._shape = payload.shape
        self._dtype = dtype_to_descr(payload.dtype)

        newLen: int = payload.nbytes
        newCap: int = max(newLen, self.capacity)
        self.length = newLen

        if newCap > self.capacity:
            self.destroy()
            self.capacity = newCap

        await super().write(payload)
        self.state = eSharedMemoryState.READY
        return self

    @property
    def name(self) -> str:
        return f"ndarray_{super().name}"

    def read(self) -> ndarray:
        """Return a view onto shared memory.

        Valid only until this slot is marked READY for reuse. Callers that
        outlive the slot lease must copy (e.g. QImage(...).copy()).
        """
        if self._shape is None or self._dtype is None:
            raise RuntimeError(
                f"Array metadata is unavailable for slot {self.name}"
            )

        segment: SharedMemory = self._segment
        if segment is None:
            segment = SharedMemory(self.name, create=False)
            self._segment = segment

        dtype = descr_to_dtype(self._dtype)
        shape: tuple[int, ...] = tuple(self._shape)
        expectedLen: int = prod(shape) * dtype.itemsize

        if self.length != expectedLen:
            raise ValueError(
                f"Array metadata requires {expectedLen} bytes, "
                f"but slot {self.name} contains {self.length} bytes"
            )
        if self.length > segment.size:
            raise ValueError(
                f"Slot {self.name} contains {self.length} bytes, "
                f"but its shared-memory capacity is {segment.size} bytes"
            )

        buffer = segment.buf[: self.length]
        return ndarray(
            shape=shape,
            dtype=dtype,
            buffer=buffer,
        )
