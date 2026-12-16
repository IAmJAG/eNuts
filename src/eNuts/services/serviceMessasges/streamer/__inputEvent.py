# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from uuid import UUID

# ====================================================================================================
from fluxCore.action.android import AndroidAction
from jAGFx.IPC.message import Message


# ====================================================================================================
class InputEvent(Message):
    """Message carrying an AndroidAction for device input injection and recording.

    Payload is the AndroidAction instance itself, preserving its subtype and
    normalized coordinate data. The ownerId identifies the target device.
    """
    def __init__(
        self,
        action: AndroidAction,
        ownerId: UUID | str | None = None,
        correlationId: UUID | None = None,
        messageId: UUID | None = None,
    ) -> None:
        super().__init__(
            payload=action,
            ownerId=ownerId,
            correlationId=correlationId,
            messageId=messageId,
            isTerminal=False,
        )

    @property
    def action(self) -> AndroidAction:
        return self.payload
