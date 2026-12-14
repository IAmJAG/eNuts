# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Any, Protocol, runtime_checkable

# ==================================================================================
from .... import eSharedMemoryState
from ...serializer import iSerializable
from ...services import iSubscription


# ==================================================================================
@runtime_checkable
class iSharedMemorySlot(iSubscription, iSerializable, Protocol):
    @property
    def capacity(self) -> int: ...
    @property
    def timestamp(self) -> int: ...
    @property
    def name(self) -> str: ...
    @property
    def state(self) -> eSharedMemoryState: ...
    @property
    def length(self) -> int: ...

    def write(self, payload: Any) -> iSharedMemorySlot: ...
    def read(self) -> Any: ...
