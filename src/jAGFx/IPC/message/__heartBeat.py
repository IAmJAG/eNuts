# ==================================================================================
from typing import Optional
from uuid import UUID

# ==================================================================================
from .__message import Message


# ==================================================================================
class Heartbeat(Message):
    def __init__(
        self, beat: float = 3.0, correlationId: Optional[UUID] = None, messageId: UUID = None
    ) -> None:
        # ownerId is stamped by own()/ownDispatch from the logical CLIENT_ID
        super().__init__(
            ownerId=None,
            payload=beat,
            correlationId=correlationId,
            messageId=messageId,
            isTerminal=True,
        )


# ==================================================================================
__all__ = ["Heartbeat"]
