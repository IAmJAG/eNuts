# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from .__message import Message


# ==================================================================================
class ReceiverStarted(Message):
    def __init__(
        self, correlationId: UUID | None = None, messageId: UUID | None = None
    ) -> None:
        super().__init__(
            ownerId=None, payload=None, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )

# ==================================================================================
__all__ = ["ReceiverStarted"]
