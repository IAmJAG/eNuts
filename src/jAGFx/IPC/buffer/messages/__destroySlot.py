# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

from jAGFx.IPC.message import Message

# ==================================================================================
from jAGFx.serializer import jsonDecode
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot


# ==================================================================================
class DestroySlot(Message):
    def __init__(
        self, name: str, ownerId: UUID | str, correlationId: UUID, messageId: UUID
    ) -> None:
        super().__init__(
            payload=name, ownerId=ownerId, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )
    
    @property
    def name(self) -> str:
        return self.payload