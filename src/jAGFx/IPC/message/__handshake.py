# ==================================================================================
from typing import Optional
from uuid import UUID

# ==================================================================================
from .__message import Message


# ==================================================================================
class Handshake(Message):
    def __init__(
        self,
        correlationId: Optional[UUID] = None, messageId: UUID = None
    ) -> None:
        super().__init__(
            ownerId=None, payload=None, correlationId=correlationId,
            messageId=messageId, isTerminal=True
        )

# ==================================================================================
__all__ = ["Handshake"]
