# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from jAGFx.IPC.message import Message
from jAGFx.serializer import jsonDecode
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot


# ==================================================================================
class StreamPacketInfo(Message):
    def __init__(
        self, ownerId: UUID | str | None = None, correlationId: UUID | None = None,
        messageId: UUID | None = None, memInfo: dict | None = None
    ) -> None:
        super().__init__(
            ownerId=ownerId, payload=memInfo, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )
        self.payload = jsonDecode(self.payload)

    @property
    def SharedMemoryInfo(self) -> iSharedMemorySlot:
        return self.payload