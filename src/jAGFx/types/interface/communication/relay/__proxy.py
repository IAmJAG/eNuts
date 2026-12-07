# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process
from typing import Callable, Protocol, runtime_checkable

# ==================================================================================
from ....__eProxyState import eProxyState
from .__relay import iRelay


# ==================================================================================
@runtime_checkable
class iProxy(iRelay, Protocol):
    @property
    def process(self) -> Process: ...
    @property
    def proxyState(self) -> eProxyState: ...
    @property
    def isActive(self) -> bool: ...
    
    def bind(self, obj: object, eventMap: dict[str, Callable]): ...
    def unbind(self, obj: object): ...
