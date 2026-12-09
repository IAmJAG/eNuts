# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio import Task
from asyncio import wait_for as waitFor
from asyncio.threads import to_thread
from collections.abc import Awaitable, Callable
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event as syncEvent
from queue import Empty
from uuid import uuid4

# ====================================================================================================
from jAGFx.services import Subscription
from jAGFx.workflow import workflow, workflowMethod

# ====================================================================================================
from ...globals.ipc import CLIENT_BEAT_EXPIRY
from ...globals.message import MESSAGE_TIMEOUT
from ...types.interface.communication.messages import iMessage
from ...types.interface.communication.relay import iRelay
from ..__exceptions import UnhandledMessageException
from ..__helper import asyncTotalClose
from ..message import Handshake
from .__messageHandlers import MESSAGE_HANDLER_MAP


# ====================================================================================================
@workflow
class Relay(iRelay, Subscription):
    def __init__(self, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue):
        super().__init__()
        self._clientId: str = clientId
        self._shutdownEvent: syncEvent = shutdownEvent
        self._inQueue: Queue = inQueue
        self._outQueue: Queue = outQueue
        self._tasks: dict[str, Task] = dict[str, Task]()

    # region [PROTOCOL]
    async def beat(self, expiry: float = CLIENT_BEAT_EXPIRY) -> None:
        """
            send beat message from client/set proxy active from proxy
        """
        raise NotImplementedError()

    async def receive(self, message: iMessage) -> bool:
        debug(f"Message [{type(message).__name__}] received")
        if type(message).__name__ == "Handshake":
            trace(
                f"Relay.receive Handshake id={self.clientId!r} "
                f"msgId={message.messageId!s} payload={message.payload!r} "
                f"handler={MESSAGE_HANDLER_MAP.get(type(message))!r}"
            )
        handled: bool =  await MESSAGE_HANDLER_MAP[type(message)](message)

        if not handled:
            raise UnhandledMessageException(message)

        return handled

    async def dispatch(self, message: iMessage, own: bool = True) -> None:
        if own: message.ownerId = self.clientId

        outQueue: Queue = self._outQueue
        if outQueue is None: raise RuntimeError("None outQueue")

        debug(f"[{self.clientId}] Dispatching [{type(message).__name__}] message, payload: {message.payload}")
        if type(message).__name__ == "Handshake":
            trace(
                f"Relay.dispatch Handshake id={self.clientId!r} "
                f"msgId={message.messageId!s} payload={message.payload!r}"
            )
        outQueue.put(message)

    async def startup(self, watch: Callable[..., Awaitable]):
        raise NotImplementedError()

    @property
    def clientId(self) -> str:
        return self._clientId

    @property
    def inQueue(self) -> Queue:
        return self._inQueue

    @property
    def outQueue(self) -> Queue:
        return self._outQueue # shared queue
    # endregion

    @workflowMethod
    async def _(self):
        trace(f"Relay.workflow `_` ENTER id={self.clientId!r} self={id(self)}")
        async def _theWatch():
            def isShuttingdown() -> bool: ...
            isShuttingdown = self._shutdownEvent.is_set

            inQueue: Queue = self._inQueue
            try:
                self.raiseEvent("STARTED", self.clientId)
                while not isShuttingdown():
                    try:
                        msg: iMessage = await to_thread(inQueue.get, True, 0.01)
                        await self.receive(msg)

                    except Empty: continue

                    except Exception as ex:
                        self.raiseEvent("ERROR", self.clientId, ex)
                        continue

            except BaseException:
                raise

            finally:
                await asyncTotalClose(inQueue)
                for task in self._tasks.values():
                    if task is not None and not task.done():
                        await waitFor(task, 0.02)
                        task.cancel()

                self.raiseEvent("STOPPED", self.clientId)

        await self.startup(_theWatch)
        trace(f"Relay.workflow `_` EXIT id={self.clientId!r}")

# ====================================================================================================
__all__ = ["Relay"]
