# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from fluxCore.configurations.scrcpy import SCRCPYConfig
from jAGFx.IPC.message import Message


# ==================================================================================
class startDeviceStream(Message):
    def __init__(
        self, ownerId: UUID | str | None = None, correlationId: UUID | None = None,
        messageId: UUID | None = None, options: SCRCPYConfig | None = None
    ) -> None:
        options = options or SCRCPYConfig()
        super().__init__(
            ownerId=ownerId, payload=options, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )
        