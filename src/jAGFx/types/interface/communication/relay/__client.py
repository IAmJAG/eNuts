# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent
from typing import Protocol, runtime_checkable

# ====================================================================================================
from .__proxy import iProxy
from .__relay import iRelay


# ====================================================================================================
@runtime_checkable
class iClient(iRelay, Protocol):
    @classmethod
    def processEntry(
        cls, clientId: str, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue, args, kwargs,
    ) -> iClient: ...

    @classmethod
    def createProxy(cls, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy: ...

    @property
    def processId(self) -> int: ...        

# ====================================================================================================
__all__ = ["iClient"]
