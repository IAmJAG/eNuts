# ==================================================================================
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Queue as asyncQueue
from asyncio import Task, to_thread
from asyncio import sleep as asyncSleep
from asyncio.queues import QueueEmpty

# ==================================================================================
from collections.abc import Awaitable, Callable
from multiprocessing import Process, Queue, current_process
from multiprocessing.synchronize import Event as syncEvent
from queue import Empty
from threading import Lock
from time import monotonic_ns
from typing import Protocol, runtime_checkable
from uuid import uuid4

# ==================================================================================
from jAGFx.IPC import asyncCloseQueue, asyncDrainQueue
from jAGFx.IPC.message import Handshake, Heartbeat, Terminate
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.workflow import workflow, workflowMethod

# ==================================================================================
from ...services import Subscription
from ...types import eProxyState
from ...types.interface.communication import iProcessHost
from ...types.interface.communication.messages import iMessage
from ...types.interface.communication.relay import iClient
from ...types.interface.services import iSubscription
from ..__helper import drainQueue
from ..message import Heartbeat, Terminate

# ==================================================================================
Handler: type = Callable[[iMessage, syncEvent, Queue], Awaitable]
CLIENT_ID: str | None = None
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

    @workflowMethod
    async def MessageHandler(self):
        def isShuttingdown() -> bool: ...
        isShuttingdown = self._shutdownEvent.is_set
        
        try:
            while not isShuttingdown():
                try:
                    msg: iMessage = await to_thread(inQueue.get, True, 0.1)
                    await messageHandler(msg, shutdownEvent, outQueue)
    
                except Empty:
                    continue
    
        finally:
            await asyncDrainQueue(inQueue)
            await asyncCloseQueue(inQueue)

    @classmethod
    async def watcher(cls, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue, messageHandler: Handler) -> iClient:
        return cls(clientId, shutdownEvent, inQueue, outQueue)

    async def messageHandler(self, message: iMessage) -> None: ...
    def dispatch(self, message: iMessage, own: bool = True): ...
    def beat(self, expiry: float = 0.1) -> None: ...
    @property
    def clientId(self) -> str: ...


# ==================================================================================
__all__ = ["Client"]


# ==================================================================================
async def _watcher(shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue, messageHandler: Handler):
    def isShuttingdown() -> bool: ...
    isShuttingdown = shutdownEvent.is_set

    try:
        while not isShuttingdown():
            try:
                msg: iMessage = await to_thread(inQueue.get, True, 0.1)
                await messageHandler(msg, shutdownEvent, outQueue)

            except Empty:
                continue

    finally:
        await asyncDrainQueue(inQueue)
        await asyncCloseQueue(inQueue)

# ==================================================================================
async def watcher(
    shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue, messageHandler: Handler,
    theWatch: Callable[..., Awaitable] | None = None, clientId: str | None = None
):
    global CLIENT_ID
    err: Exception | BaseException | None = None

    try:
        # Logical client key used as message.ownerId and ProcessHost.proxies key.
        # Prefer explicit clientId from ProcessHost; PID fallback is last resort only.
        CLIENT_ID = clientId if clientId is not None else str(current_process().ident)
        theWatch = theWatch or _watcher
        watcherTask: Task = createTask(theWatch, shutdownEvent, inQueue, outQueue, messageHandler)

        handShake: Handshake = Handshake()
        await ownDispatch(outQueue, handShake)
        await watcherTask

    except BaseException as bex:
        err = bex
        raise

    finally:
        terminated: Terminate = Terminate(error=err)
        await ownDispatch(outQueue, terminated)

# ==================================================================================
async def beat(shutdownEvent: syncEvent, queue: Queue):
    def isShuttingDown() -> bool: ...
    isShuttingDown = shutdownEvent.is_set

    BEAT: float = 2.0
    MARGIN: float = 0.2
    INTERVAL: float = max(0.05, BEAT - MARGIN)
    while not isShuttingDown():
        heartbeat: Heartbeat = Heartbeat(BEAT)
        verbose(f"Sending Heartbeat beat={BEAT}")
        await ownDispatch(queue, heartbeat)
        await asyncSleep(INTERVAL)

# ==================================================================================
async def own(msg: iMessage) -> iMessage:
    msg.messageId = uuid4()
    msg.ownerId = CLIENT_ID
    return msg

# ==================================================================================
async def dispatch(outQueue: Queue, msg: iMessage):
    outQueue.put(msg)

# ==================================================================================
async def ownDispatch(outQueue: Queue, msg: iMessage):
    msg: iMessage = await own(msg)
    await dispatch(outQueue, msg)

# ==================================================================================
__all__ = ["dispatch", "own", "ownDispatch", "watcher"]
