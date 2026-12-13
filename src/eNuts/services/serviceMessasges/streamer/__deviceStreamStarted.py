# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.message import Started


# ==================================================================================
class DeviceStreamStarted(Started):
    def __init__(
        self, device: iDevice | None = None, ownerId: UUID | str | None = None,
        correlationId: UUID | None = None, messageId: UUID | None = None
    ) -> None:
        super().__init__(
            payload=device, ownerId=ownerId, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )

    @property
    def device(self) -> iDevice:
        return self.payload