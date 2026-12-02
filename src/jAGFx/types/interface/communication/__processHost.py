# ==================================================================================
from __future__ import annotations

# ==================================================================================
from collections.abc import Awaitable, Callable
from multiprocessing import Queue
from multiprocessing.synchronize import Event as syncEvent
from typing import Protocol, runtime_checkable

# ==================================================================================
from ....globals.services import C_DEFAULT_STOP_TIMEOUT
from ..services import iService
from .proxy import iProxy
from .messages import iMessage

# ==================================================================================
Handler: type = Callable[[iMessage, syncEvent, Queue], Awaitable]
# ==================================================================================

# ==================================================================================
@runtime_checkable
class iProcessHost(iService, Protocol):
    @property
    def proxies(self) -> dict[str, iProxy]: ...
    def running(self, clientId: str | None = None) -> bool: ...
    def start(self, worker: Callable[..., Awaitable], proxyType: iProxy, clientId: str, handler: Handler, *args, **kwargs) -> iProxy: ...
    def stop(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> None: ...

# ==================================================================================
__all__ = ["iProcessHost"]
