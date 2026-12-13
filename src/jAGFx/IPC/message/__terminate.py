# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from typing import Optional
from uuid import UUID

# ====================================================================================================
from ...types.interface.serializer import iSerializable
from .__error import ErrorPayload, errorPayloadFromException
from .__message import Message


# ====================================================================================================
class Terminate(Message):
    def __init__(
        self, error: BaseException | ErrorPayload | None = None,
        ownerId: UUID | str | None = None, correlationId: UUID | None = None,
        messageId: UUID | None = None, isTerminal: bool = True        
    ) -> None:

        payload: ErrorPayload | None

        if error is None: payload = None
        elif isinstance(error, ErrorPayload): payload = error
        else: payload = errorPayloadFromException(inner=error)

        super().__init__(
            ownerId=ownerId, payload=payload, correlationId=correlationId, messageId=messageId,
            isTerminal=isTerminal,
        )

# ==================================================================================
__all__ = ["Terminate"]
