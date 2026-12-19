# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from enum import Enum
from uuid import UUID

# ====================================================================================================
from jAGFx.IPC.message import Message


# ====================================================================================================
class RecordingControl(Message):
    """Control message for recording session lifecycle."""
    class Command(Enum):
        START = "start"
        STOP = "stop"
        ABORT = "abort"

    def __init__(
        self,
        command: Command,
        deviceId: str,
        ownerId: UUID | str | None = None,
        correlationId: UUID | None = None,
        messageId: UUID | None = None,
        width: int = 0,
        height: int = 0,
    ) -> None:
        if ownerId is None:
            ownerId = deviceId
        payload = {
            "command": command.value,
            "deviceId": deviceId,
            "width": width,
            "height": height,
        }
        super().__init__(
            payload=payload,
            ownerId=ownerId,
            correlationId=correlationId,
            messageId=messageId,
            isTerminal=False,
        )

    @property
    def command(self) -> Command:
        return self.Command(self.payload["command"])

    @property
    def deviceId(self) -> str:
        return self.payload["deviceId"]

    @property
    def width(self) -> int:
        return self.payload.get("width", 0)

    @property
    def height(self) -> int:
        return self.payload.get("height", 0)


# ==================================================================================
class RecordingControlAck(Message):
    """Acknowledgement response for a RecordingControl command.

    Sent by Tensor back to the UI to confirm START/STOP/ABORT success or
    failure. Correlated to the original request via correlationId.
    """
    def __init__(
        self,
        command: RecordingControl.Command,
        success: bool,
        deviceId: str,
        correlationId: UUID | None = None,
        messageId: UUID | None = None,
        errorMessage: str | None = None,
    ) -> None:
        payload = {
            "command": command.value,
            "success": success,
            "deviceId": deviceId,
            "errorMessage": errorMessage,
        }
        super().__init__(
            payload=payload,
            ownerId=deviceId,
            correlationId=correlationId,
            messageId=messageId,
            isTerminal=False,
        )

    @property
    def command(self) -> RecordingControl.Command:
        return RecordingControl.Command(self.payload["command"])

    @property
    def success(self) -> bool:
        return self.payload["success"]

    @property
    def deviceId(self) -> str:
        return self.payload["deviceId"]

    @property
    def errorMessage(self) -> str | None:
        return self.payload.get("errorMessage")
