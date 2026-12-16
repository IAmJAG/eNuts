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
