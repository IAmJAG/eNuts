# ==================================================================================
from __future__ import annotations

from collections.abc import Awaitable, Callable

# ==================================================================================
from multiprocessing import Queue
from typing import Protocol, runtime_checkable

# ==================================================================================
from .....globals.ipc import CLIENT_BEAT_EXPIRY
from .....types.interface.communication.messages import iMessage
from .....types.interface.services import iSubscription


# ==================================================================================
@runtime_checkable
class iRelay(iSubscription, Protocol):
    async def beat(self, expiry: float = CLIENT_BEAT_EXPIRY) -> None: ... # send beat message from client/set proxy active from proxy
    async def receive(self, message: iMessage) -> bool: ...
    async def dispatch(self, message: iMessage, own: bool = True) -> None: ... 
    async def startup(self, watch: Callable[..., Awaitable]): ...

    @property
    def clientId(self) -> str: ...
    @property
    def inQueue(self) -> Queue: ...  
    @property
    def outQueue(self) -> Queue: ... # shared queue

# ==================================================================================
__all__ = ["iRelay"]
