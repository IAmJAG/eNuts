# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio import Task
from asyncio import gather as asyncGather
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
from ...types.interface.communication.messages import iMessage
from ...types.interface.communication.relay import iRelay
from ..__helper import asyncTotalClose
from ..message import Error, ReceiverStarted, ReceiverStopped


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
        ...

    async def dispatch(self, message: iMessage) -> None:
        outQueue: Queue = self._outQueue
        if outQueue is None: raise RuntimeError("None outQueue")

        verbose(f"[{self.clientId}] Dispatching [{type(message).__name__}] message, payload: {message.payload}")        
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
        debug(f"ENTER id={self.clientId!r}")
        async def _theWatch():
            def isShuttingdown() -> bool: ...
            isShuttingdown = self._shutdownEvent.is_set

            inQueue: Queue = self._inQueue
            try:
                await self.dispatch(ReceiverStarted(ownerId=self.clientId))
                while not isShuttingdown():
                    try:
                        msg: iMessage = await to_thread(inQueue.get, True, 0.01)
                        await self.receive(msg)

                    except Empty:
                        continue

                    except Exception as ex:
                        err: Error = Error("Reciever exeption", inner=ex)
                        await self.dispatch(err)
                        raise 

            except BaseException as ex:  # noqa: TRY203
                raise

            finally:
                await asyncTotalClose(inQueue)
                tasks: list[Task] = [
                    task
                    for task in self._tasks.values()
                    if task is not None and not task.done()
                ]

                for task in tasks: 
                    if not task.done(): task.cancel()

                if tasks:
                    await asyncGather(*tasks, return_exceptions=True)

                await self.dispatch(ReceiverStopped(ownerId=self.clientId))

        await self.startup(_theWatch)
        debug(f"EXIT id={self.clientId!r}")

# ====================================================================================================
__all__ = ["Relay"]
