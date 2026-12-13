# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio import Task
from asyncio import run as asyncioRun
from asyncio import sleep as asyncSleep
from asyncio import to_thread as toThread
from collections.abc import Awaitable, Callable
from multiprocessing import Process, Queue, current_process
from multiprocessing.synchronize import Event as syncEvent

# ====================================================================================================
from jAGFx.logging import (
    VERBOSE,
    addFileHandler,
    setupLogging,
    stopLogging,
    suppressedLogger,
)
from jAGFx.workflow import workflow
from utilities import THIRD_PARTY_LOG_LEVEL, THIRD_PARTY_LOGGERS

# ====================================================================================================
from ...globals.ipc import CLIENT_BEAT_EXPIRY, CLIENT_BEAT_MARGIN
from ...globals.services import LOG_LEVEL
from ...types.interface.communication.messages import iMessage
from ...types.interface.communication.relay import iClient, iProxy
from ..__exceptions import UnhandledMessageException
from ..message import Handshake, Heartbeat
from .__messageHandlers import MESSAGE_HANDLER_MAP
from .__proxy import Proxy
from .__relay import Relay

# ====================================================================================================
_TASK_BEAT: str = "BEAT_TASK"
# ====================================================================================================

# ====================================================================================================
class Client(iClient, Relay):
    def __init__(self, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue):
        Relay.__init__(self, clientId, shutdownEvent, inQueue, outQueue)
        self._processId: int = current_process().ident        
        MESSAGE_HANDLER_MAP[Handshake] = self._handshake
        self._isActive: bool = False

    async def receive(self, message: iMessage) -> bool:
        debug(f"Message [{type(message).__name__}] received")
        handled: bool =  await MESSAGE_HANDLER_MAP[type(message)](message)

        if not handled:
            raise UnhandledMessageException(message)

        return handled

    async def beat(self, expiry: float = CLIENT_BEAT_EXPIRY, margin: float = CLIENT_BEAT_MARGIN) -> None:
        def isShuttingDown() -> bool: ...
        isShuttingDown = self._shutdownEvent.is_set

        interval: float = max(0.05, expiry - margin)
        while not isShuttingDown():
            heartbeat: Heartbeat = Heartbeat(beat=expiry, ownerId=self.clientId)
            debug(f"[{self.processId}] Sending Heartbeat beat={expiry}", color="blue")
            await self.dispatch(heartbeat)
            trace(f"Interval {interval}")
            await asyncSleep(interval)

    #region [MESSAGE HANDLERS]
    async def _handshake(self, message: Handshake):
        trace(f"ENTER id={self.clientId!r} ")
        self._tasks[_TASK_BEAT] = createTask(self.beat)
        return True
    #endregion

    @classmethod
    def processEntry(cls, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue, args, kwargs,) -> iClient:
        async def _runner(_logFileName: str, event: syncEvent, *args, **kwargs):
            setupLogging("", LOG_LEVEL)
            suppressedLogger(THIRD_PARTY_LOGGERS, THIRD_PARTY_LOG_LEVEL)
            addFileHandler(_logFileName, LOG_LEVEL)
            
            debug(f"Creating client class={cls.__name__!r} id={clientId!r}")
            client: iClient = cls(clientId, shutdownEvent, inQueue, outQueue, *args, **kwargs)
            debug(f"client constructed class={cls.__name__!r}")            
            await toThread(event.wait)

        try:
            logFilename = clientId or f"{cls.__name__}_{current_process().ident!s}"
            asyncioRun(_runner(logFilename, shutdownEvent, *args, **kwargs))

        finally:
            stopLogging()

    @classmethod
    def createProxy(cls, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy:
        return Proxy(clientId, process, shutdownEvent, outQueue, inQueue)

    async def startup(self, watch: Callable[..., Awaitable]):
        debug("ENTER", color="blue")
        task: Task = createTask(watch)

        handShake: Handshake = Handshake(ownerId=self.clientId)
        verbose(f"dispatch Handshake id={self.clientId!r}")
        await self.dispatch(handShake)
        await task
        debug("EXIT", color="blue")

    @property
    def processId(self) -> int:
        return self._processId

# ====================================================================================================
__all__ = ["Client"]
