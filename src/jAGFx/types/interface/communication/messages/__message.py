# ==================================================================================
from typing import Protocol, runtime_checkable
from uuid import UUID

# ==================================================================================
from ...serializer import iSerializable


# ==================================================================================
@runtime_checkable
class iMessage(iSerializable, Protocol):
    @property
    def payload(self) -> iSerializable | None: ...
    @property
    def correlationId(self) -> UUID | None: ...
    @property
    def messageId(self) -> UUID: ...
    @property
    def ownerId(self) -> UUID | str: ...
    @property
    def timestamp(self) -> int:  ...
    @property
    def isTerminal(self) -> bool:  ...

__all__ = ["iMessage"]
