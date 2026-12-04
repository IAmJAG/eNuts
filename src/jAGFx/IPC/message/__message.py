# ==================================================================================
from time import monotonic_ns
from uuid import UUID, uuid4

# ==================================================================================
from jAGFx.serializer import Serializable
from jAGFx.types.interface.serializer import iSerializable

# ==================================================================================
from ...globals.message import MESSAGE_TIMEOUT
from ...types.interface.communication import iMessage


# ==================================================================================
class Message(iMessage, Serializable):
    def __init__(
        self, 
        ownerId: UUID | str, payload: iSerializable, correlationId: UUID, 
        messageId: UUID, isTerminal: bool,
    ) -> None:
        super().__init__()
        self._ownerId: UUID | str = ownerId
        self._payload: iSerializable = payload

        self._correlationId: UUID = correlationId or uuid4()        
        self._messageId: UUID = messageId or uuid4()

        self._isTerminal: bool = isTerminal        
        self._timestamp: int = monotonic_ns()

        self.Properties.extend(
            [
                "ownerId", "payload", "correlationId",
                "messageId", "isTerminal", "timestamp",
            ]
        )

    @property
    def payload(self) -> iSerializable:
        return self._payload

    @payload.setter
    def payload(self, value: iSerializable) -> None:
        self._payload = value

    @property
    def correlationId(self) -> UUID: 
        return self._correlationId

    @property
    def messageId(self) -> UUID: 
        return self._messageId

    @messageId.setter
    def messageId(self, value: UUID):
        self._messageId = value

    @property
    def ownerId(self) -> UUID | str: 
        return self._ownerId

    @ownerId.setter
    def ownerId(self, value: UUID | str):
        self._ownerId = value

    @property
    def timestamp(self) -> int: 
        return self._timestamp

    @property
    def isTerminal(self) -> bool: 
        return self._isTerminal

# ==================================================================================
__all__ = ["Message"]
