# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from uuid import UUID

# ====================================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.message import Message


# ====================================================================================================
class _deviceUpdate(Message):
    def __init__(
        self, device: iDevice | None = None, ownerId: UUID | str | None = None,
        correlationId: UUID | None = None, messageId: UUID | None = None, isTerminal: bool | None = True,
    ) -> None:
        super().__init__(
            ownerId=ownerId, payload=device, correlationId=correlationId, messageId=messageId,
            isTerminal=isTerminal
        )

    @property
    def device(self) -> iDevice: 
        return self.payload

# ====================================================================================================
class DeviceAdded(_deviceUpdate): ...

# ====================================================================================================
class DeviceRemoved(_deviceUpdate): ...
