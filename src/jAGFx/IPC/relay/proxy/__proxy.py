# ==================================================================================
from __future__ import annotations

# ==================================================================================
import inspect

# ==================================================================================
from asyncio import Queue as asyncQueue
from asyncio import Task
from asyncio import sleep as asyncSleep
from asyncio.queues import QueueEmpty
from multiprocessing import Process, Queue
from threading import Lock, RLock
from time import monotonic_ns

# ==================================================================================
from ....globals.ipc import CLIENT_BEAT_EXPIRY, CLIENT_BEAT_MARGIN, MESSAGE_QUEUE_SIZE
from ....globals.others import ENDSIGNAL
from ....services import Subscription
from ....types import eProxyState
from ....types.interface.communication.messages import iMessage
from ....types.interface.communication.relay import iProxy
from ...__helper import drainQueue
from ...message import Heartbeat, Terminate


# ==================================================================================
class Proxy(iProxy, Subscription):
    def __init__(self, clientId: str, process: Process, outQueue: Queue | None = None):
        super().__init__()

        self._expiry: int = int(CLIENT_BEAT_EXPIRY * 1e9) + monotonic_ns()
        self._identity: str = clientId
        self._process: Process = process
        self._outQueue: Queue | None = outQueue

        self._proxyState: eProxyState = eProxyState.PENDING
        self._expiryTask: Task | None = None
        self._messageQueue: asyncQueue = asyncQueue(MESSAGE_QUEUE_SIZE)
        self._queueTask: Task | None = None

        self._beatLock: RLock = RLock()
    
    def beat(self, expiry: float = CLIENT_BEAT_EXPIRY) -> None:
        with self._beatLock:
            now: int = monotonic_ns()
            safeExpiry: float = max(0.05, expiry + CLIENT_BEAT_MARGIN)
            durationNs: int = int(safeExpiry * 1e9)            

            self._expiry = now + durationNs

            # Cancel previous expiry (its done callback must be ignored)
            oldTask: Task = self._expiryTask
            if oldTask is not None and not oldTask.done():
                self._expiryTask = None
                oldTask.cancel()

            def _expire(task: Task) -> None:
                # Ignore cancelled tasks and any task that is no longer current
                if task.cancelled() or task is not self._expiryTask: return

                # A newer beat (including the Handshake ACK) has already extended the deadline
                if monotonic_ns() < self._expiry: return
                self.proxyState = eProxyState.DORMANT
                verbose(f"[{self.clientId}] Heartbeat expired.")                

            newTask: Task = createTask(asyncSleep, safeExpiry)
            newTask.add_done_callback(_expire)
            self._expiryTask = newTask
            self.proxyState = eProxyState.ACTIVE

    async def dispatch(self, message: iMessage, own: bool = True) -> None: ...

    async def processMessage(self, message: iMessage, handled: bool = False): ...

    @property
    def queue(self) -> Queue: ...
    @property
    def process(self) -> Process: ...
    @property
    def proxyState(self) -> eProxyState: ...
    @property
    def clientId(self) -> str: ...
    @property
    def expiry(self) -> int: ...    

    @classmethod
    def _isCalledFromAllowedFactory(cls) -> bool:
        frame = inspect.currentframe()
        try:
            # Frame 0: _isCalledFromAllowedFactory
            # Frame 1: _ProxyMeta.__call__
            # Frame 2: actual caller of Proxy(...) / subclass(...)
            callerFrame = frame.f_back.f_back if frame and frame.f_back else None
            if callerFrame is None: return False

            # Must be the static factory named createProxy
            if callerFrame.f_code.co_name != "createProxy":
                return False

            # Staticmethod has no self; resolve the owning class.
            owner: type | None = None

            # classmethod path (cls in locals)
            clsLocal = callerFrame.f_locals.get("cls")
            if isinstance(clsLocal, type):  owner = clsLocal

            else:
                # staticmethod / nested: co_qualname is "Class.createProxy" or "Outer.Inner.createProxy"
                qualname = callerFrame.f_code.co_qualname
                if "." in qualname:
                    classPath = qualname.rsplit(".", 1)[0]
                    parts = classPath.split(".")
                    candidate = callerFrame.f_globals.get(parts[0])
                    for part in parts[1:]:
                        if candidate is None:
                            break
                        candidate = getattr(candidate, part, None)

                    if isinstance(candidate, type):
                        owner = candidate

            if owner is None: return False

            # Owning class must be a descendant of iProxy
            try:
                return issubclass(owner, cls)

            except TypeError:
                return False

        finally:
            del frame

    async def push(self, message: iMessage) -> None:
        queue: asyncQueue = self._messageQueue
        messageType: str = type(message).__name__
        state: eProxyState = self.proxyState

        if type(message).__name__ == "startDeviceStream":
            trace(f"Proxy queued message={messageType} state={state.name} queueSize={queue.qsize()}",color="red")    

        # DORMANT is recoverable: its message processor remains alive. Do not
        # discard device/domain messages merely because the heartbeat deadline
        # expired; the next Heartbeat will restore ACTIVE independently.
        shouldQueue: bool = (state is eProxyState.ACTIVE or isinstance(message, (Heartbeat, Terminate)))

        if shouldQueue:
            if queue.full():
                dropped: iMessage | object = await queue.get()
                verbose(
                    f"Proxy queue full; discarded oldest={type(dropped).__name__} "
                    f"before enqueueing={messageType}"
                )
            
            await queue.put(message)
            verbose(f"Proxy queued message={messageType} state={state.name} queueSize={queue.qsize()}")
            return

        trace(f"Proxy dropped message={messageType} state={state.name}", color="red")

    def send(self, message: iMessage) -> None:
        """Parent → child. Puts the message on the dedicated outbound queue."""
        if self._outQueue is None:
            warning(f"Proxy has no outbound queue; cannot send {type(message).__name__}")
            return
        self._outQueue.put(message)
        trace(f"Proxy sent message={type(message).__name__} to child", color="cyan")

    async def processMessage(self, message: iMessage, handled: bool = False):        
        if handled: return
        if isinstance(message, Heartbeat):
            verbose(f"Heartbeat received [{self.proxyState.name}]")
            self.beat(float(message.payload))
            handled = True

        if isinstance(message, Terminate):
            verbose(f"Process termination recieved [{self.identity}]")
            self.proxyState = eProxyState.TERMINATED
            handled = True

        if not handled:
            verbose(f"Proxy received unhandled message={type(message).__name__} payload={message.payload}")        

    async def _messageProc(self):
        queue: asyncQueue = self._messageQueue
        while True:
            msg: iMessage | object = await queue.get()
            if msg is ENDSIGNAL: break
            trace(f"Proxy MESSAGE RECEIVED... {type(msg).__name__}: {msg.payload}", color="yellow")
            await self.processMessage(msg, False)

    @property
    def process(self) -> Process: 
        return self._process
    
    @property
    def proxyState(self) -> eProxyState:
        with self._beatLock:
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

            queueTask: Task | None = self._queueTask
            if queueTask is None or queueTask.done():
                try:                
                    drainQueue(self._messageQueue)

                except QueueEmpty:
                    pass

                queueTask = createTask(self._messageProc)

                # If the processor exits while we are still ACTIVE, restart it.
                def _restartIfActive(task: Task) -> None:
                    if task.cancelled(): return
                    if (self.proxyState == eProxyState.ACTIVE and (self._queueTask is None or self._queueTask.done())):
                        self.proxyState = eProxyState.ACTIVE

                queueTask.add_done_callback(_restartIfActive)

            else:
                if value == eProxyState.TERMINATED:
                    createTask(self._messageQueue.put, ENDSIGNAL)

            self._queueTask = queueTask

    @property
    def identity(self) -> str:
        return self._identity

    @property
    def expiry(self) -> int:
        return self._expiry
