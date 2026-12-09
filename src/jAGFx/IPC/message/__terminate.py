# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Optional
from uuid import UUID

# ==================================================================================
from .__error import ErrorPayload, errorPayloadFromException
from .__message import Message


# ==================================================================================
class Terminate(Message):
    def __init__(
        self,
        correlationId: UUID | None = None,
        messageId: UUID | None = None,
        isTerminal: bool | None = False,
        error: BaseException | ErrorPayload | None = None,
    ) -> None:
        payload: ErrorPayload | None
        if error is None: payload = None
        elif isinstance(error, ErrorPayload): payload = error
        else: payload = errorPayloadFromException(inner=error)

        super().__init__(
            ownerId=None, payload=payload, correlationId=correlationId,
            messageId=messageId, isTerminal=isTerminal,
        )

# ==================================================================================
__all__ = ["Terminate"]
