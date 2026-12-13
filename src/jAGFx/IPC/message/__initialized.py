# ====================================================================================================
from __future__ import annotations

from uuid import UUID

# ====================================================================================================
from ...types.interface.serializer import iSerializable
from .__message import Message


# ====================================================================================================
class Initialized(Message):
    def __init__(
        self, ownerId: UUID | str | None = None, correlationId: UUID | None = None,
        messageId: UUID | None = None
    ) -> None:
        super().__init__(
            payload=None, ownerId=ownerId, correlationId=correlationId, messageId=messageId
        )
   
    def _validate(self, payload: iSerializable | None, ownerId: UUID | str | None) -> None:
        if payload is not None:
            raise TypeError("Initialized message does not accept a payload.")

# ====================================================================================================
__all__ = ["Initialized"]
