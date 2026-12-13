# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from jAGFx.IPC.message import Message


# ==================================================================================
class FinishedDecoding(Message):
    def __init__(
        self, smName: str, ownerId: UUID | str | None = None,
        correlationId: UUID | None = None, messageId: UUID | None = None,
    ) -> None:
        super().__init__(
            payload=smName, ownerId=ownerId, correlationId=correlationId,
            messageId=messageId, isTerminal=True
        )

    @property
    def SharedMemoryName(self) -> str:
        return self.payload
