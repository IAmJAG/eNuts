# ==================================================================================
from typing import Optional
from uuid import UUID

# ==================================================================================
from .__message import Message


# ==================================================================================
class Error(Message):
    def __init__(
        self, correlationId: Optional[UUID] = None, messageId: UUID = None,
        ex: Exception | None = None
    ) -> None:
        super().__init__(
            ownerId=None, payload=ex, correlationId=correlationId,
            messageId=messageId, isTerminal=True
        )

# ==================================================================================
__all__ = ["Error"]
