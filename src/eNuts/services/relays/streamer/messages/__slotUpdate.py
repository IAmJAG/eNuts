# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from jAGFx.IPC.message import Message
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot


# ==================================================================================
class SlotUpdate(Message):
    def __init__(
        self, slot: iSharedMemorySlot, ownerId: UUID | str | None = None,
        correlationId: UUID | None = None, messageId: UUID | None = None,
    ) -> None:
        encodeSlot: dict = slot.encode()
        super().__init__(
            ownerId=ownerId, payload=encodeSlot, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )