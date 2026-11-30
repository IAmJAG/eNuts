# ==================================================================================
from typing import Optional
from uuid import UUID

# ==================================================================================
from .__message import Message


# ==================================================================================
class Information(Message):
    def __init__(self, message: str, correlationId: Optional[UUID], messageId: UUID) -> None:
        # ownerId is stamped by own()/ownDispatch from the logical CLIENT_ID
        super().__init__(
            ownerId=None,
            payload=message,
            correlationId=correlationId,
            messageId=messageId,
            isTerminal=True,
        )


# ==================================================================================
__all__ = ["Information"]
