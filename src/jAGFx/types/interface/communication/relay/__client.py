# ==================================================================================
from __future__ import annotations

# ==================================================================================
from collections.abc import Awaitable, Callable
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent
from typing import Protocol, runtime_checkable

# ==================================================================================
from .....types.interface.communication.messages import iMessage
from .....types.interface.services import iSubscription
from .__proxy import iProxy

# ==================================================================================
Handler: type = Callable[[iMessage, syncEvent, Queue], Awaitable]
CLIENT_ID: str | None = None
# ==================================================================================

# ==================================================================================
@runtime_checkable
class iClient(iSubscription, Protocol): 
    @staticmethod
    async def processEntry(
        clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue,
        args, kwargs
    ) -> iClient: ...

    @staticmethod
    def createProxy(self, clientId: str, process: Process, outQueue: Queue) -> iProxy: ...

    async def handleMessage(self, message: iMessage) -> bool: ...
    def dispatch(self, message: iMessage, own: bool = True): ...
    def beat(self, expiry: float = 0.1) -> None: ...
    
    @property
    def clientId(self) -> str: ...

# ==================================================================================
__all__ = ["iClient"]
