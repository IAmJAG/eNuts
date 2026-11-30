# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.message import Message


# ==================================================================================
class DeviceDiscoveryStarted(Message):
    def __init__(
        self,
        ownerId: UUID | str | None = None,
        correlationId: UUID | None = None,
        messageId: UUID | None = None,
    ) -> None:
        super().__init__(
            ownerId=ownerId,
            payload=None,
            correlationId=correlationId,
            messageId=messageId,
            isTerminal=True,
        )

    @property
    def devices(self) -> dict[str, iDevice] | iDevice:
        return self.payload
