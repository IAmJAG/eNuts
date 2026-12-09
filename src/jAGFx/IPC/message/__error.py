# ==================================================================================
from typing import Optional
from uuid import UUID

# ==================================================================================
from .__message import Message


class CompoundException(Exception):
    def __init__(self, message: str, inner: Exception, *args):
        super().__init__(message, *args)
        self._innerException: Exception = inner

    @property
    def InnerException(self) -> Exception:
        return self._innerException


# ==================================================================================
class Error(Message):
    def __init__(
        self, correlationId: Optional[UUID] = None, messageId: UUID = None,
        message: str | None = None, inner: Exception | None = None
    ) -> None:
        ex: CompoundException = CompoundException(message, inner)
        super().__init__(
            ownerId=None, payload=ex, correlationId=correlationId,
            messageId=messageId, isTerminal=True
        )

# ==================================================================================
__all__ = ["Error"]
