# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from uuid import UUID

# ====================================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.message import Message


# ====================================================================================================
class DeviceListInitialized(Message):
    def __init__(
        self, devices: dict[str, iDevice] | None = None, ownerId: UUID | str | None = None,
        correlationId: UUID | None = None,
        messageId: UUID | None = None, isTerminal: bool | None = True,
    ) -> None:
        super().__init__(
            ownerId=ownerId, payload=devices,
            correlationId=correlationId, messageId=messageId,
            isTerminal=isTerminal
        )

    @property
    def devices(self) -> dict[str, iDevice]: 
        return self.payload