# ====================================================================================================
from typing import overload
from uuid import UUID

# ====================================================================================================
from .__message import Message

# ====================================================================================================
DEFAULT_HEARTBEAT_RATE: float = 3.0 # 3 every second
# ====================================================================================================

# ====================================================================================================
class Heartbeat(Message):
    def __init__(
        self,
        beat: float | None = None,
        ownerId: UUID | str | None = None,
        correlationId: UUID | None = None,
        messageId: UUID | None = None,
    ) -> None:
        if (beat is None) != (ownerId is None):
            raise TypeError("beat and ownerId must be provided together.")

        beat = DEFAULT_HEARTBEAT_RATE if beat is None else beat

        super().__init__( payload=beat, ownerId=ownerId, correlationId=correlationId,
            messageId=messageId,
            isTerminal=True,
        )

# ====================================================================================================
__all__ = ["Heartbeat"]
