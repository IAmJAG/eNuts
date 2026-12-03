# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task, to_thread
from asyncio import sleep as asyncSleep

# ==================================================================================
from collections.abc import Awaitable, Callable
from multiprocessing import Queue, current_process
from multiprocessing.synchronize import Event as syncEvent
from queue import Empty
from uuid import uuid4

# ==================================================================================
from jAGFx.IPC import asyncCloseQueue, asyncDrainQueue
from jAGFx.IPC.message import Handshake, Heartbeat
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.workflow import workflow, workflowMethod

# ==================================================================================
from ...services import Subscription
from ...types.interface.communication.messages import iMessage
from ...types.interface.communication.relay import iClient
from ..message import Heartbeat
from .__messageHandlers import MESSAGE_HANDLER_MAP

# ==================================================================================
Handler: type = Callable[[iMessage, syncEvent, Queue], Awaitable]
# ==================================================================================


# ==================================================================================
@workflow
class Client(iClient, Subscription):
    def __init__(self, clientId: str | None, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> None:
        super().__init__()
        self._shutdownEvent = shutdownEvent
        self._inQueue = inQueue
        self._outQueue = outQueue
        self._clientId: str = clientId or str(current_process().ident)
        self._processId: int = current_process().ident

    @workflowMethod
    async def _(self):
        async def _theWatch():
            def isShuttingdown() -> bool: ...
            isShuttingdown = self._shutdownEvent.is_set

            inQueue: Queue = self._inQueue        
            try:
                while not isShuttingdown():
                    try:
                        msg: iMessage = await to_thread(inQueue.get, True, 0.1)
                        await self.messageHandler(msg)
        
                    except Empty:
                        continue
        
            finally:
                await asyncDrainQueue(inQueue)
                await asyncCloseQueue(inQueue)

        handShake: Handshake = Handshake()
        watcher: Task = createTask(_theWatch)

        await self.dispatch(handShake)
        await watcher

    @classmethod
    async def watcher(cls, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iClient:
        client: iClient = cls(clientId, shutdownEvent, inQueue, outQueue)        
        return client

    async def handleMessage(self, message: iMessage, handled: bool = False) -> None:        
        handled = MESSAGE_HANDLER_MAP[type(message)](message)
        return handled

    def dispatch(self, message: iMessage, own: bool = True): 
        if own:            
            message.ownerId = self._clientId
            message.messageId = uuid4()

        outQueue: Queue = self._outQueue
        debug(f"[{self.processId}] Dispatching [{type(message).__name__}] message, payload: {message.payload}")
        outQueue.put(message)

    async def beat(self, expiry: float = 2.0, margin: float = 0.2) -> None:
        def isShuttingDown() -> bool: ...
        isShuttingDown = self._shutdownEvent.is_set    

        interval: float = max(0.05, expiry - margin)
        while not isShuttingDown():
            heartbeat: Heartbeat = Heartbeat(expiry)
            debug(f"[{self.processId}] Sending Heartbeat beat={expiry}")
            await self.dispatch(heartbeat)
            await asyncSleep(interval)

    @property
    def clientId(self) -> str:
        return self._clientId

    @property
    def processId(self) -> int:
        return self._processId


# ==================================================================================
__all__ = ["Client"]
