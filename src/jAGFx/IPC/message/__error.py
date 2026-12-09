# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import current_process
from threading import current_thread
from traceback import extract_tb
from typing import Any, Optional
from uuid import UUID

# ==================================================================================
from jAGFx.serializer import Serializable

# ==================================================================================
from .__message import Message


# ==================================================================================
class ErrorPayload(Serializable):
    """Picklable error body for IPC. No live Exception objects on the wire."""

    def __init__(
        self,
        message: str = "",
        typeName: str = "",
        tracePath: list[str] | None = None,
        origin: dict[str, Any] | None = None,
        sources: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__()
        self._message: str = message or ""
        self._typeName: str = typeName or ""
        self._tracePath: list[str] = list(tracePath or [])
        self._origin: dict[str, Any] = dict(origin or {})
        self._sources: list[dict[str, Any]] = list(sources or [])
        self.Properties.extend(
            ["message", "typeName", "tracePath", "origin", "sources"]
        )

    @property
    def message(self) -> str:
        return self._message

    @property
    def typeName(self) -> str:
        return self._typeName

    @property
    def tracePath(self) -> list[str]:
        return self._tracePath

    @property
    def origin(self) -> dict[str, Any]:
        return self._origin

    @property
    def sources(self) -> list[dict[str, Any]]:
        return self._sources

    def getTrace(self) -> dict[str, Any]:
        """Compatible with utilities.__frame.formatTrace."""
        label = (
            f"{self._typeName}: {self._message}"
            if self._typeName
            else self._message
        )
        return {
            "Message": label,
            "Origin": self._origin
            or {"Process": "", "ThreadId": -1, "ThreadName": ""},
            "Sources": self._sources
            or [
                {
                    "File": path,
                    "LineNo": -1,
                    "Package": "",
                    "Module": "",
                    "Class": "",
                    "Member": "",
                }
                for path in self._tracePath
            ],
        }

    def __str__(self) -> str:
        head = (
            f"{self._typeName}: {self._message}"
            if self._typeName
            else self._message
        )
        if not self._tracePath:
            return head
        return head + "\n" + "\n".join(f"\t{path}" for path in self._tracePath)

    def __repr__(self) -> str:
        return (
            f"ErrorPayload(typeName={self._typeName!r}, message={self._message!r}, "
            f"frames={len(self._tracePath)})"
        )


# ==================================================================================
def errorPayloadFromException(
    message: str | None = None,
    inner: BaseException | None = None,
) -> ErrorPayload:
    """
    Build a picklable ErrorPayload from an optional message and live exception.

    Captures type name, text, process/thread origin, and a readable
    ``file:lineno in name`` path. The live exception is not retained.
    """
    typeName = type(inner).__name__ if inner is not None else ""
    text = message if message is not None else (str(inner) if inner is not None else "")

    frames = extract_tb(inner.__traceback__) if inner is not None and inner.__traceback__ else []
    tracePath = [f"{frame.filename}:{frame.lineno} in {frame.name}" for frame in frames]
    sources = [
        {
            "File": frame.filename,
            "LineNo": frame.lineno,
            "Package": "",
            "Module": "",
            "Class": "",
            "Member": frame.name,
        }
        for frame in frames
    ]

    process = current_process()
    thread = current_thread()
    origin = {
        "Process": process.name,
        "ThreadId": thread.ident,
        "ThreadName": thread.name,
    }

    return ErrorPayload(
        message=text,
        typeName=typeName,
        tracePath=tracePath,
        origin=origin,
        sources=sources,
    )


# ==================================================================================
class Error(Message):
    """
    Terminal IPC message carrying a picklable ErrorPayload.

    Prefer ``Error(message=..., inner=ex)`` on the child; the constructor
    converts the live exception into an ErrorPayload so Queue.put/get
    never pickles a BaseException (avoids CompoundException unpickle failure).
    """

    def __init__(
        self,
        correlationId: Optional[UUID] = None,
        messageId: UUID | None = None,
        message: str | None = None,
        inner: BaseException | None = None,
        payload: ErrorPayload | None = None,
    ) -> None:
        body: ErrorPayload = (
            payload
            if payload is not None
            else errorPayloadFromException(message=message, inner=inner)
        )
        super().__init__(
            ownerId=None,
            payload=body,
            correlationId=correlationId,
            messageId=messageId,
            isTerminal=True,
        )


# ==================================================================================
__all__ = ["Error", "ErrorPayload", "errorPayloadFromException"]
