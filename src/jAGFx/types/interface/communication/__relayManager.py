# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from collections.abc import Awaitable, Callable
from multiprocessing import Queue
from multiprocessing.synchronize import Event as syncEvent
from typing import Protocol, runtime_checkable

# ==================================================================================
from ....globals.services import C_DEFAULT_STOP_TIMEOUT
from ..services import iService
from .messages import iMessage
from .relay import iClient, iProxy

# ==================================================================================
Handler: type = Callable[[iMessage, syncEvent, Queue], Awaitable]
# ==================================================================================

# ==================================================================================
@runtime_checkable
class iRelayManager(iService, Protocol):
    @property
    def clients(self) -> dict[str, iProxy]: ...
    @property
    def name(self) -> str: ...

    def start(self, clientId: str, clientType: iClient, *args, **kwargs) -> iProxy: ...
    def stop(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> Task | None: ...
    async def WaitForShutdown(self) -> None: ...

# ==================================================================================
__all__ = ["iRelayManager"]
