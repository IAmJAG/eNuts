# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from asyncio import sleep as asyncSleep
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent
from queue import Empty
from threading import RLock
from time import monotonic_ns
from typing import Awaitable, Callable

# ==================================================================================
from ...globals.ipc import CLIENT_BEAT_EXPIRY, CLIENT_BEAT_MARGIN
from ...types import eProxyState
from ...types.interface.communication.messages import iMessage
from ...types.interface.communication.relay import iProxy
from ..__helper import drainQueue
from ..message import Heartbeat, Terminate
from .__relay import Relay


# ==================================================================================
class Proxy(iProxy, Relay):
    def __init__(self, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy: 
        Relay.__init__(self, clientId=clientId, shutdownEvent=shutdownEvent, inQueue=inQueue, outQueue=outQueue)
        self._process: Process = process
        self._proxyState: eProxyState = eProxyState.PENDING
        self._expiryTask: Task | None = None
        self._beatLock: RLock = RLock()

    async def beat(self, expiry: float = CLIENT_BEAT_EXPIRY, margin: float = CLIENT_BEAT_MARGIN) -> None:  
        with self._beatLock:
            # Margin large enough to absorb multiprocessing queue + to_thread + asyncio scheduling latency.
            safeExpiry: float = max(0.05, expiry + margin)            
            durationNs: int = int(safeExpiry * 1e9)
            now: int = monotonic_ns()

            expiry = now + durationNs
            # Cancel previous expiry (its done callback must be ignored)
            
            oldTask: Task | None = self._expiryTask
            if oldTask is not None and not oldTask.done():
                self._expiryTask = None
                oldTask.cancel()

            def _expire(task: Task) -> None:
                # Ignore cancelled tasks and any task that is no longer current
                if task.cancelled() or task is not self._expiryTask: return
                
                if monotonic_ns() < expiry: return # A newer beat (including the Handshake ACK) has already extended the deadline
                
                self.proxyState = eProxyState.DORMANT
                trace("Heartbeat expired", color="red")

            newTask: Task = createTask(asyncSleep, safeExpiry)
            newTask.add_done_callback(_expire)
            self._expiryTask = newTask
            self.proxyState = eProxyState.ACTIVE

    async def receive(self, message: iMessage) -> bool:
        if self.proxyState == eProxyState.ACTIVE or isinstance(message, (Heartbeat, Terminate)): 
            await Relay.receive(self, message=message)

    async def receive(self, message: iMessage) -> bool:
        if isinstance(message, Heartbeat):
            await self.beat(message.payload)
            return True

        if self.proxyState != eProxyState.ACTIVE and not isinstance(message, Terminate):
            return False

        return await Relay.receive(self, message=message)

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
                
                if self._proxyState == eProxyState.ACTIVE:
                    drainQueue(self.inQueue)
                    drainQueue(self.outQueue)
                
                self.raiseEvent("STATE_CHANGED", value, oldValue)
                
