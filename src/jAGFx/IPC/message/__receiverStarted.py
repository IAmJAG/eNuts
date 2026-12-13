# ====================================================================================================
from __future__ import annotations

from uuid import UUID

# ====================================================================================================
from ...types.interface.serializer import iSerializable
from .__message import Message
from .__started import Started


# ====================================================================================================
class ReceiverStarted(Started):
    def __init__(
        self, ownerId: UUID | str | None = None, correlationId: UUID | None = None,
        messageId: UUID | None = None
    ) -> None:
        super().__init__(
            payload=None, ownerId=ownerId, correlationId=correlationId, messageId=messageId
        )

# ====================================================================================================
__all__ = ["ReceiverStarted"]
