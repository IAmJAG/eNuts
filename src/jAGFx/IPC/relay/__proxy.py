# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from asyncio import sleep as asyncSleep
from collections.abc import Awaitable, Callable
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent
from threading import RLock
from time import monotonic_ns

# ==================================================================================
from jAGFx.workflow import workflow
from utilities import findNextBitFlag, removeBitFlag

# ==================================================================================
from ...globals.ipc import CLIENT_BEAT_EXPIRY, CLIENT_BEAT_MARGIN
from ...types import eProxyState
from ...types.interface.communication.messages import iMessage
from ...types.interface.communication.relay import iProxy
from ..__exceptions import UnhandledMessageException
from ..message import Handshake, Heartbeat, ReceiverStarted, ReceiverStopped, Terminate
from .__messageHandlers import clearProxyHandlers, getProxyHandler, setProxyHandler
from .__relay import Relay

# ==================================================================================
_PROBE_FLAG_ATTR_NAME: str = "__PROBE_FLAG__"
# ==================================================================================


# ==================================================================================
@workflow()
class Proxy(iProxy, Relay):
    def __init__(self, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy:
        Relay.__init__(self, clientId=clientId, shutdownEvent=shutdownEvent, inQueue=inQueue, outQueue=outQueue)
        self._process: Process = process
        self._proxyState: eProxyState = eProxyState.PENDING
        self._expiryTask: Task | None = None
        self._beatLock: RLock = RLock()
        
        setProxyHandler(clientId, Heartbeat, self._heartbeat)
        setProxyHandler(clientId, Handshake, self._handshake)
        setProxyHandler(clientId, ReceiverStarted, self._receiverStarted)
        setProxyHandler(clientId, ReceiverStopped, self._receiverStopped)

        self._probesMask: int = 0
        self._eventMap: dict[int, dict[str, Callable]] = dict[int, dict[str, Callable]]()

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

                if monotonic_ns() < expiry: return

                self.proxyState = eProxyState.DORMANT
                debug("Heartbeat expired", color="red")

            newTask: Task = createTask(asyncSleep, safeExpiry)
            newTask.add_done_callback(_expire)
            self._expiryTask = newTask
            self.proxyState = eProxyState.ACTIVE            

#region [MESSAGE HANDLERS]
    async def _heartbeat(self, message: Heartbeat) -> bool:
        await self.beat(float(message.payload))
        message.payload ="ECHO"
        await self.dispatch(message)
        return True

    async def _handshake(self, message: iMessage) -> bool:
        debug(f"ENTER id={self.clientId!r} ")
        message.payload = "ACKNOWLEDGED"        
        await self.dispatch(message)
        debug(f"dispatch ACK id={self.clientId!r} ")
        return True

    async def _receiverStarted(self, message: ReceiverStarted) -> bool:
        self.raiseEvent("RECEIVER_STARTED", self)
        return True

    async def _receiverStopped(self, message: ReceiverStopped) -> bool:
        self.raiseEvent("RECEIVER_STOPPED", self)
        return True
#endregion
    
    @property
    def isActive(self) -> bool:         
        return self.proxyState == eProxyState.ACTIVE

    async def receive(self, message: iMessage) -> bool:
        if not (self.isActive or isinstance(message, (Handshake, Terminate, Heartbeat))):
            return True

        msgType = type(message)
        try: 
            handler = getProxyHandler(self.clientId, msgType)            

        except Exception as ex:
            warning("Unhandled message", ex)

        finally:            
            handled: bool = False if handler is None else await handler(message)
            if not handled: 
                warning("Unhandled message", UnhandledMessageException(message))
        
        return handled

    def clearHandlers(self) -> None:
        clearProxyHandlers(self.clientId)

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
                debug(f"State changed from {oldValue.name} to {value.name}")
                self.raiseEvent("STATE_CHANGED", value, oldValue)

    def subscribe(self, event, callback):
        warning("invalid subscription, please use bind")

    def _subscribe(self, event, callback):
        if event not in self._callbacks:
            self._callbacks[event] = []

        if callback in self._callbacks[event]:
            warning(f"Callback for event '{event}' already exists.")
            return

        self._callbacks[event].append(callback)

    def raiseEvent(self, event, *args, **kwargs):
        # GUARD, do not raise event if there are no subscriber
        # this will make it the only way to subscribe is thru bind
        if self._probesMask > 0:
            super().raiseEvent(event, *args, **kwargs)

    def _bindEvents(self, flag: int, map: dict[str, Callable]): 
        if flag not in self._eventMap:
            self._eventMap[flag] = dict[str, Callable]()

        for event, callback in map.items():
            self._eventMap[flag][event] = callback
            self._subscribe(event, callback)

    def _unbindEvents(self, flag: int):        
        if flag not in self._eventMap: return
        for event, callback in self._eventMap[flag].items():
            self.unsubscribe(event, callback)
        del self._eventMap[flag]

    def bind(self, obj: object, eventMap: dict[str, Callable]):
        mask: int = self._probesMask
        flag: int = findNextBitFlag(mask)
        self._bindEvents(flag, eventMap)
        
        setattr(obj, _PROBE_FLAG_ATTR_NAME, flag)
        self._probesMask = mask | flag

    def unbind(self, obj: object): 
        mask: int = self._probesMask
        flag: int | None = getattr(obj, _PROBE_FLAG_ATTR_NAME, None)
        if flag is None: return

        self._unbindEvents(flag)

        self._probesMask = removeBitFlag(mask, flag)
                    
# ==================================================================================
__all__ = ["Proxy"]
