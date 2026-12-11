# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from jAGFx.IPC.message import Message
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot


# ==================================================================================
class RequestToWrite(Message):
    def __init__(
        self, name: str, ownerId: UUID | str | None = None,
        correlationId: UUID | None = None, messageId: UUID | None = None,
    ) -> None:        
        super().__init__(
            ownerId=ownerId, payload=name, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )