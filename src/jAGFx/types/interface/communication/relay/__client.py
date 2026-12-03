# ==================================================================================
from __future__ import annotations

# ==================================================================================
from collections.abc import Awaitable, Callable
from multiprocessing import Queue
from multiprocessing.synchronize import Event as syncEvent
from typing import Protocol, runtime_checkable

# ==================================================================================
from .....types.interface.communication.messages import iMessage
from .....types.interface.services import iSubscription

# ==================================================================================
Handler: type = Callable[[iMessage, syncEvent, Queue], Awaitable]
CLIENT_ID: str | None = None
# ==================================================================================

# ==================================================================================
@runtime_checkable
class iClient(iSubscription, Protocol): 
    @staticmethod
    async def watcher(shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iClient: ...
    async def messageHandler(self, message: iMessage) -> None: ...
    def dispatch(self, message: iMessage, own: bool = True): ...
    def beat(self, expiry: float = 0.1) -> None: ...
    @property
    def clientId(self) -> str: ...

# ==================================================================================
__all__ = ["iClient"]
