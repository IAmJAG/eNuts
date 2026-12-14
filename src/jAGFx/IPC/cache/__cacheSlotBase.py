# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from multiprocessing.shared_memory import SharedMemory
from time import monotonic_ns
from typing import Any

# ====================================================================================================
from ...serializer import Serializable
from ...services import Subscription
from ...types import eSharedMemoryState
from ...types.interface.communication.buffer import iSharedMemorySlot


# ====================================================================================================
class cacheSlotBase(iSharedMemorySlot, Subscription, Serializable):
    def __init__(self, name: str = "", capacity: int = 0) -> None:
        Subscription.__init__(self)
        Serializable.__init__(self)
        self._state: eSharedMemoryState = eSharedMemoryState.IDLE

        self._length = 0
        self._name = name

        self._timestamp: int = monotonic_ns()
        self._capacity: int = capacity
        self._segment: SharedMemory | None = None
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

    @timestamp.setter
    def timestamp(self, value: int):
        self._timestamp = value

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

    async def write(self, payload: Any) -> iSharedMemorySlot:
        try:
            self.timestamp = monotonic_ns()
            self.raiseEvent("PAYLOAD_UPDATE", self.name, payload)
            return self

        except Exception:
            raise

    def read(self) -> Any:
        raise NotImplementedError()

    def destroy(self):
        segment: SharedMemory = self._segment
        if segment is None: return
        segment.close()
        self._segment = None

    def _copy(self, other: iSharedMemorySlot) -> iSharedMemorySlot:
        self._state = other._state
        self._name = other._name
        self._length = other._length
        self._timestamp = other._timestamp
        self._capacity = other._capacity
