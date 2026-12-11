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
        self, slotName: str, state: eSharedMemoryState, ownerId: UUID | str | None = None,
        correlationId: UUID | None = None, messageId: UUID | None = None,
    ) -> None:
        
        payload: object = object()
        setattr(payload, "name", slotName)
        setattr(payload, "state", state)

        super().__init__(
            ownerId=ownerId, payload=payload, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )