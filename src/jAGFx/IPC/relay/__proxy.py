# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from asyncio import sleep as asyncSleep
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent
from threading import RLock
from time import monotonic_ns
from typing import Awaitable, Callable

# ==================================================================================
from jAGFx.workflow import workflow

# ==================================================================================
from ...globals.ipc import CLIENT_BEAT_EXPIRY, CLIENT_BEAT_MARGIN
from ...types import eProxyState
from ...types.interface.communication.messages import iMessage
from ...types.interface.communication.relay import iProxy
from ..__exceptions import UnhandledMessageException
from ..message import Handshake, Heartbeat, Terminate
from .__messageHandlers import MESSAGE_HANDLER_MAP
from .__relay import Relay


# ==================================================================================
@workflow()
class Proxy(iProxy, Relay):
    def __init__(self, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy:
        Relay.__init__(self, clientId=clientId, shutdownEvent=shutdownEvent, inQueue=inQueue, outQueue=outQueue)
        self._process: Process = process
        self._proxyState: eProxyState = eProxyState.PENDING
        self._expiryTask: Task | None = None
        self._beatLock: RLock = RLock()
        MESSAGE_HANDLER_MAP[Heartbeat] = self._heartbeat
        MESSAGE_HANDLER_MAP[Handshake] = self._handshake

    async def beat(self, expiry: float = CLIENT_BEAT_EXPIRY, margin: float = CLIENT_BEAT_MARGIN) -> None:
        with self._beatLock:
            # Margin large enough to absorb multiprocessing queue + to_thread + asyncio scheduling latency.
            safeExpiry: float = max(0.05, expiry + margin)
            durationNs: int = int(safeExpiry * 1e9)
            now: int = monotonic_ns()

            expiry = now + durationNs

            oldTask: Task | None = self._expiryTask
            if oldTask is not None and not oldTask.done():
                self._expiryTask = None
                oldTask.cancel()

            def _expire(task: Task) -> None:
                if task.cancelled() or task is not self._expiryTask:
                    return

                if monotonic_ns() < expiry:
                    return

                self.proxyState = eProxyState.DORMANT
                trace("Heartbeat expired", color="red")

            newTask: Task = createTask(asyncSleep, safeExpiry)
            newTask.add_done_callback(_expire)
            self._expiryTask = newTask
            self.proxyState = eProxyState.ACTIVE

#region [MESSAGE HANDLERS]
    async def _heartbeat(self, message: iMessage) -> bool:
        await self.beat(float(message.payload))
        return True

    async def _handshake(self, message: iMessage) -> bool:
        message.payload = "ACKNOWLEDGED"
        await self.dispatch(message)
        return True
#endregion
    @property
    def isActive(self) -> bool:         
        return self.proxyState == eProxyState.ACTIVE

    async def receive(self, message: iMessage) -> bool:        
        if self.isActive or isinstance(message, (Handshake, Terminate, Heartbeat)):
            return await super().receive(message=message)

        return True

    async def startup(self, watch: Callable[..., Awaitable]):
        task: Task = createTask(watch)
        await task

    @property
    def process(self) -> Process:
        return self._process

    @property
    def proxyState(self) -> eProxyState:
        return self._proxyState

    @proxyState.setter
    def proxyState(self, value: eProxyState):
        assert isinstance(value, eProxyState)
        with self._beatLock:
            if self._proxyState != value:
                oldValue: eProxyState = self._proxyState

                self._proxyState = value
                trace(f"State changed from {oldValue.name} to {value.name}")
                self.raiseEvent("STATE_CHANGED", value, oldValue)


# ==================================================================================
__all__ = ["Proxy"]
