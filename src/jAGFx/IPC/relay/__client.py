# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio import Task
from asyncio import run as asyncioRun
from asyncio import sleep as asyncSleep
from asyncio import to_thread as toThread
from multiprocessing import Process, Queue, current_process
from multiprocessing.synchronize import Event as syncEvent
from typing import Awaitable, Callable

# ====================================================================================================
from jAGFx.IPC.message import Heartbeat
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
from ..message import Handshake, Heartbeat
from .__messageHandlers import MESSAGE_HANDLER_MAP
from .__proxy import Proxy
from .__relay import Relay


# ====================================================================================================
class Client(iClient, Relay):
    def __init__(self, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue):
        trace("ENTER", color="blue")
        Relay.__init__(self, clientId=clientId, shutdownEvent=shutdownEvent, inQueue=inQueue, outQueue=outQueue)
        self._processId: int = current_process().ident
        self._task: Task | None = None
        trace("EXIT", color="blue")
        
    async def beat(self, expiry: float = CLIENT_BEAT_EXPIRY, margin: float = CLIENT_BEAT_MARGIN) -> None:  
        def isShuttingDown() -> bool: ...
        isShuttingDown = self._shutdownEvent.is_set    

        interval: float = max(0.05, expiry - margin)
        while not isShuttingDown():
            heartbeat: Heartbeat = Heartbeat(expiry)
            trace(f"[{self.processId}] Sending Heartbeat beat={expiry}", color="blue")
            await self.dispatch(heartbeat)
            await asyncSleep(interval)

    async def receive(self, message: iMessage) -> bool:
        msgType: type[iMessage] = type(message)
        trace(f"Message [{msgType.__name__}] received", color="red")
        if isinstance(message, Handshake):
            task: Task = createTask(self.beat)
            self._task = task
            await task
            return True
            
        handled: Callable[[iMessage], Awaitable] = await MESSAGE_HANDLER_MAP[msgType](message)
        if handled: return True
        
        await Relay.receive(self, message=message)
            
    @classmethod
    def processEntry(cls, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue, args, kwargs,) -> iClient:
        async def _runner(_logFileName: str, event: syncEvent, *args, **kwargs):
            # setup logging
            setupLogging("", LOG_LEVEL)
            suppressedLogger(THIRD_PARTY_LOGGERS, THIRD_PARTY_LOG_LEVEL)        
            addFileHandler(_logFileName, LOG_LEVEL)

            trace(f"Creating client... {clientId}", color="red")
            client: iClient = cls(clientId, shutdownEvent, inQueue, outQueue, *args, **kwargs)

            await toThread(event.wait)

        try:
            logFilename = clientId or f"{cls.__name__}_{current_process().ident!s}"
            asyncioRun(_runner(logFilename, shutdownEvent, *args, **kwargs))

        finally:
            stopLogging()

    @classmethod
    def createProxy(cls, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy: 
        return Proxy(clientId=clientId, process=process, shutdownEvent=shutdownEvent, inQueue=outQueue, outQueue=inQueue)

    async def startup(self, watch: Callable[..., Awaitable]):    
        trace("ENTER", color="blue")    
        task: Task = createTask(watch)   

        handShake: Handshake = Handshake()
        await self.dispatch(handShake)
        await task
        trace("EXIT", color="blue")    

    @property
    def processId(self) -> int: 
        return self._processId

# ====================================================================================================
__all__ = ["Client"]
