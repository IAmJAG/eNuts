# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from jAGFx.IPC.message import Message
from jAGFx.serializer import jsonDecode
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot
from jAGFx.types.interface.serializer import iSerializable


# ==================================================================================
class StreamPacketInfo(Message):
    def __init__(
        self, packetInfo: iSerializable, ownerId: UUID | str | None = None, correlationId: UUID | None = None,
        messageId: UUID | None = None
    ) -> None:
        # self, payload: iSerializable, ownerId: UUID | str, correlationId: UUID, 
        # messageId: UUID, isTerminal: bool,
        super().__init__(
            payload=packetInfo, ownerId=ownerId, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )
        self.payload = jsonDecode(self.payload)

    @property
    def SharedMemoryInfo(self) -> iSharedMemorySlot:
        return self.payload