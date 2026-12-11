# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from jAGFx.IPC.message import Message
from jAGFx.types import eSharedMemoryState


# ==================================================================================
class SlotStateChanged(Message):
    def __init__(
            self, name: str, state: eSharedMemoryState, ownerId: UUID | str,
            correlationId: UUID, messageId: UUID
        ) -> None:                
        super().__init__(
            payload=(name, state), ownerId=ownerId, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )

    @property
    def name(self) -> str:
        return self.payload[0]

    @property
    def state(self) -> eSharedMemoryState:
        return self.payload[1]