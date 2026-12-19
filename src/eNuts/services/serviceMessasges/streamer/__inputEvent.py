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

    inputTimestampNs is the authoritative source UI event time captured at the
    KG Recorder event handler. Message.timestamp (inherited) is the
    message-construction/transport diagnostic timestamp and is distinct from
    inputTimestampNs.
    """
    def __init__(
        self,
        action: AndroidAction,
        inputTimestampNs: int,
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
        self._inputTimestampNs = int(inputTimestampNs)
        self.Properties.append("inputTimestampNs")

    @property
    def action(self) -> AndroidAction:
        return self.payload

    @property
    def inputTimestampNs(self) -> int:
        return self._inputTimestampNs
