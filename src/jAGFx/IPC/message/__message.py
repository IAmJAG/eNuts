# ====================================================================================================
from time import monotonic_ns

# ====================================================================================================
from typing import Optional, overload
from uuid import UUID, uuid4

# ====================================================================================================
from jAGFx.serializer import Serializable
from jAGFx.types.interface.serializer import iSerializable

# ====================================================================================================
from ...globals.message import MESSAGE_TIMEOUT
from ...types.interface.communication import iMessage


class Message(iMessage, Serializable):
    def __init__(
        self, payload: iSerializable | None = None, ownerId: UUID | str | None = None,
        correlationId: UUID | None = None, messageId: UUID | None = None, isTerminal: bool = False,
    ) -> None:

        self._validate(payload, ownerId)

        super().__init__()

        self._ownerId = ownerId
        self._payload = payload
        self._correlationId = correlationId or uuid4()
        self._messageId = messageId or uuid4()
        self._isTerminal = isTerminal
        self._timestamp = monotonic_ns()

        self.Properties.extend([
            "payload", "ownerId", "correlationId",
            "messageId", "isTerminal", "timestamp",
        ])
    
    def _validate( self, payload: iSerializable | None, ownerId: UUID | str | None) -> None:
        if (payload is None) != (ownerId is None):
            raise TypeError("payload and ownerId must be provided together.")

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
