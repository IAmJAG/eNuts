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
from threading import Lock
from time import monotonic_ns

# ==================================================================================
from ...services import Subscription
from ...types import eClientState
from ...types.interface.communication import iProcessHost
from ...types.interface.communication.client import iClient
from ...types.interface.communication.messages import iMessage
from ..__helper import drainQueue
from ..message import Heartbeat, Terminate

# ==================================================================================
QUEUE_SIZE: int = 32
DEFAULT_EXPIRY: float = 2.0
ENDSIGNAL: object = object()
# ==================================================================================

# ==================================================================================
class _ClientMeta(type(iClient)):
    def __call__(cls, *args, **kwargs):
        if not cls._isCalledFromAllowedFactory():
            raise RuntimeError(
                "Client and all subclasses MUST be created inside ProcessHost.start."
            )
        return super().__call__(*args, **kwargs)

    @staticmethod
    def _isCalledFromAllowedFactory() -> bool:
        frame = inspect.currentframe()
        try:
            # Walk until we find the caller of the constructor
            # Frame 0: _isCalledFromAllowedFactory
            # Frame 1: _ClientMeta.__call__
            # Frame 2: actual caller of Client(...) / subclass(...)
            callerFrame = frame.f_back.f_back if frame and frame.f_back else None
            if callerFrame is None:
                return False

            functionName = callerFrame.f_code.co_name
            me = callerFrame.f_locals.get("self")
            if me is None:
                return False

            return functionName == "start" and isinstance(me, iProcessHost)

        finally:
            del frame

# ==================================================================================
class Client(iClient, Subscription, metaclass=_ClientMeta):
    def __init__(self, clientId: str, process: Process, outQueue: Queue | None = None):
        super().__init__()

        self._expiry: int = int(DEFAULT_EXPIRY * 1e9) + monotonic_ns()
        self._identity: str = clientId
        self._process: Process = process
        self._outQueue: Queue | None = outQueue

        self._clientState: eClientState = eClientState.PENDING
        self._expiryTask: Task | None = None
        self._messageQueue: asyncQueue = asyncQueue(QUEUE_SIZE)
        self._queueTask: Task | None = None
        self._beatLock: Lock = Lock()

    def beat(self, expiry: float = 0.1) -> None:
        with self._beatLock:
            # Margin large enough to absorb multiprocessing queue + to_thread + asyncio scheduling latency.
            MARGIN: float = 1.0
            safeExpiry: float = max(0.05, expiry + MARGIN)

            durationNs: int = int(safeExpiry * 1e9)
            now: int = monotonic_ns()

            self._expiry = now + durationNs

            # Cancel previous expiry (its done callback must be ignored)
            oldTask: Task | None = self._expiryTask
            if oldTask is not None and not oldTask.done():
                self._expiryTask = None
                oldTask.cancel()

            def _expire(task: Task) -> None:
                # Ignore cancelled tasks and any task that is no longer current
                if task.cancelled() or task is not self._expiryTask:
                    return
                # A newer beat (including the Handshake ACK) has already extended the deadline
                if monotonic_ns() < self._expiry:
                    return
                trace("Heartbeat expired")
                self.clientState = eClientState.DORMANT

            newTask: Task = createTask(asyncSleep, safeExpiry)
            newTask.add_done_callback(_expire)
            self._expiryTask = newTask
            self.clientState = eClientState.ACTIVE

    async def push(self, message: iMessage) -> None:
        queue: asyncQueue = self._messageQueue
        messageType: str = type(message).__name__
        state: eClientState = self.clientState

        if type(message).__name__ == "startDeviceStream":
            trace(f"Client queued message={messageType} state={state.name} queueSize={queue.qsize()}",color="red")    

        # DORMANT is recoverable: its message processor remains alive. Do not
        # discard device/domain messages merely because the heartbeat deadline
        # expired; the next Heartbeat will restore ACTIVE independently.
        shouldQueue: bool = (state is eClientState.ACTIVE or isinstance(message, (Heartbeat, Terminate)))

        if shouldQueue:
            if queue.full():
                dropped: iMessage | object = await queue.get()
                verbose(
                    f"Client queue full; discarded oldest={type(dropped).__name__} "
                    f"before enqueueing={messageType}"
                )
            
            await queue.put(message)
            verbose(f"Client queued message={messageType} state={state.name} queueSize={queue.qsize()}")
            return

        trace(f"Client dropped message={messageType} state={state.name}", color="red")


    def send(self, message: iMessage) -> None:
        """Parent → child. Puts the message on the dedicated outbound queue."""
        if self._outQueue is None:
            warning(f"Client has no outbound queue; cannot send {type(message).__name__}")
            return
        self._outQueue.put(message)
        trace(f"Client sent message={type(message).__name__} to child", color="cyan")

    async def processMessage(self, message: iMessage, handled: bool = False):        
        if handled: return
        if isinstance(message, Heartbeat):
            verbose(f"Heartbeat received [{self.clientState.name}]")
            self.beat(float(message.payload))
            handled = True

        if isinstance(message, Terminate):
            verbose(f"Process termination recieved [{self.identity}]")
            self.clientState = eClientState.TERMINATED
            handled = True

        if not handled:
            verbose(f"Client received unhandled message={type(message).__name__} payload={message.payload}")        

    async def _messageProc(self):
        queue: asyncQueue = self._messageQueue
        while True:
            msg: iMessage | object = await queue.get()
            if msg is ENDSIGNAL: break
            trace(f"Client MESSAGE RECEIVED... {type(msg).__name__}: {msg.payload}", color="yellow")
            await self.processMessage(msg, False)

    @property
    def process(self) -> Process: 
        return self._process
    
    @property
    def clientState(self) -> eClientState:
        return self._clientState

    @clientState.setter
    def clientState(self, value: eClientState):
        assert isinstance(value, eClientState)
        if self._clientState != value:
            oldValue: eClientState = self._clientState
            self._clientState = value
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
                if (self.clientState == eClientState.ACTIVE and (self._queueTask is None or self._queueTask.done())):
                    self.clientState = eClientState.ACTIVE

            queueTask.add_done_callback(_restartIfActive)

        else:
            # Only TERMINATED stops the processor. DORMANT must keep it alive so the
            # next Heartbeat can be processed and call beat() to recover.        
            if value == eClientState.TERMINATED:
                createTask(self._messageQueue.put, ENDSIGNAL)

        self._queueTask = queueTask

    @property
    def identity(self) -> str:
        return self._identity

    @property
    def expiry(self) -> int:
        return self._expiry
