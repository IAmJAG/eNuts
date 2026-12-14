# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from typing import Optional
from uuid import UUID

# ====================================================================================================
from jAGFx.IPC.message import Message
from jAGFx.serializer import jsonDecode
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot


# ====================================================================================================
class slotTransportBase(Message):
    def __init__(
            self, slot: iSharedMemorySlot, ownerId: Optional(UUID | str)  = None,
            correlationId: UUID | None = None, messageId: Optional(UUID) = None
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
            raise RuntimeError("Invalid slot type")  # noqa: TRY004
        return slot

    @property
    def slot(self) -> iSharedMemorySlot:
        return self.payload

# ====================================================================================================
class SlotCreated(slotTransportBase): ...
class SlotUpdated(slotTransportBase): ...
class SlotStateChanged(slotTransportBase): ...