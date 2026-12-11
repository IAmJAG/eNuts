# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from jAGFx.IPC.message import Message
from jAGFx.serializer import jsonDecode
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot


# ==================================================================================
class SlotCreated(Message):
    def __init__(
            self, slot: iSharedMemorySlot, ownerId: UUID | str,
            correlationId: UUID, messageId: UUID
        ) -> None:
        slotDict: dict = slot.encode()
        super().__init__(
            payload=slotDict, ownerId=ownerId, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )

    @property
    def payload(self):
        slot: iSharedMemorySlot = jsonDecode(super().payload)
        if not isinstance(slot, iSharedMemorySlot): 
            raise RuntimeError("Invalid slot type")                
        return slot

    @property
    def slot(self) -> iSharedMemorySlot:
        return self.payload