# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process, Queue
from typing import Protocol, runtime_checkable

# ==================================================================================
from ....__eProxyState import eProxyState
from ...communication.messages import iMessage
from ...services import iSubscription


# ==================================================================================
@runtime_checkable
class iProxy(iSubscription, Protocol):
    def beat(self, expiry: float = 0.1) -> None: ...
    def push(self, message: iMessage) -> None: ...

    async def processMessage(self, message: iMessage, handled: bool = False): ...

    @property
    def queue(self) -> Queue: ...
    @property
    def process(self) -> Process: ...
    @property
    def proxyState(self) -> eProxyState: ...
    @property
    def identity(self) -> str: ...
    @property
    def expiry(self) -> int: ...    
