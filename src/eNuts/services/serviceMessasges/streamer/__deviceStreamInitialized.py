# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from uuid import UUID

# ====================================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.message import Initialized


# ====================================================================================================
class DeviceStreamInitialized(Initialized):
    def __init__(
        self, ownerId: UUID | str | None = None, correlationId: UUID | None = None,
        messageId: UUID | None = None, device: iDevice = None
    ) -> None:
        super().__init__(
            ownerId=ownerId, payload=device, correlationId=correlationId,
            messageId=messageId, isTerminal=True,
        )

    @property
    def device(self) -> iDevice:
        return self.payload