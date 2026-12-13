# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from uuid import UUID

# ====================================================================================================
from jAGFx.IPC.message import Message


# ====================================================================================================
class DeviceDiscoveryStopped(Message):
    def __init__(
        self, ownerId: UUID | str | None = None, correlationId: UUID | None = None,
        messageId: UUID | None = None
    ) -> None:
        super().__init__(
            payload=None, ownerId=ownerId, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )
