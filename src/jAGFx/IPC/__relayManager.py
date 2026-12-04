# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import CancelledError, Task, to_thread
from collections.abc import Awaitable, Callable
from multiprocessing import Event, Process, Queue
from multiprocessing.synchronize import Event as syncEvent
from queue import Empty

# ==================================================================================
from jAGFx.services import (
    C_DEFAULT_STOP_TIMEOUT,
    Subscription,
)

# ==================================================================================
from ..types.interface.communication import iProcessHost
from ..types.interface.communication.messages import iMessage
from ..types.interface.communication.relay import iClient, iProxy
from .__exceptions import ProxyNotFoundException
from .__helper import asyncCloseQueue, asyncDrainQueue, closeQueue, drainQueue
from .message import Handshake


# ==================================================================================
class RelayManager(Subscription, iProcessHost):
    def __init__(self, name: str) -> None:
        self._clients: dict[str, iProxy] = dict[str, iProxy]()

        self._inQueue: Queue | None = None
        
        self._receiverTask: Task | None = None
        self._name: str = name

        self._shutdownEvent: syncEvent | None = None

        self._stopTask: Task | None = None

    async def stopAsync(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> None:
        if not self._clients and self._receiverTask is None: return

        self.raiseEvent("ON_STOPPING")
        shutdownEvent: syncEvent = self._shutdownEvent
        try:            
            if shutdownEvent is not None and not shutdownEvent.is_set():
                shutdownEvent.set()

            task: Task = self._receiverTask
            try: 
                await task

            except (CancelledError, Exception): pass

            await to_thread(self._stopProcesses, timeout, forced)

        finally:
            self._shutdownEvent = None
            await self._closeQueues()            
            self.raiseEvent("ON_STOPPED")

    def _stopProcesses(self, timeout: float, forced: bool) -> None:
        for _, client in self.clients.items():
            process = client.process

            if process is None: continue

            if process.is_alive():
                if forced: process.terminate()

                process.join(timeout)

                if process.is_alive():
                    process.terminate()
                    process.join(timeout)

                if process.is_alive():
                    process.kill()
                    process.join(1.0)

            process.close()
        self.clients.clear()

    def _resourceCleanup(self, clientId: str) -> None:            
            proxy: iProxy = self.clients.pop(clientId, None)
            if proxy is not None:
                process: Process | None = proxy.process

                clientQueue: Queue = proxy.queue
                drainQueue(clientQueue)
                closeQueue(clientQueue)                    
    
                if process is not None:
                    if process.is_alive():
                        process.terminate()
                        process.join()
    
                    process.close()
    
            if not self.clients:                
                if self._shutdownEvent is not None and not self._shutdownEvent.is_set():
                    self._shutdownEvent.set()

                sharedQueue: Queue = self._inQueue
                task = self._receiverTask                
    
                if task is not None and not task.done(): task.cancel()
    
                drainQueue(sharedQueue)    
                closeQueue(sharedQueue)

                self._receiverTask = None
                self._inQueue = None
                self._shutdownEvent = None

    def _createProcess(
            self, clientId: str, clientType: type[iClient], 
            shutdownEvent: syncEvent, clientQueue: Queue, sharedQueue: Queue, 
            *args, **kwargs,
        ) -> Process:            
            process = Process(
                target=clientType.processEntry,
                args=(clientId, shutdownEvent, clientQueue, sharedQueue, clientId) + args,
                kwargs=kwargs,
                daemon=True,
                name=clientId,
            )
            return process
    
    async def _receiver(self) -> None:
        try:            
            queue: Queue = self._inQueue
            shutdownEvent: syncEvent = self._shutdownEvent

            def isShuttingdown() -> bool: ...
            isShuttingdown = shutdownEvent.is_set

            while not isShuttingdown():
                try:                    
                    message: iMessage = await to_thread(queue.get, True, 0.1)

                except Empty: continue
                self.raiseEvent("MESSAGE_RECEIVED", message=message)

        except Exception:
            await self.stopAsync(forced=True)
            raise

        finally:
            if not isShuttingdown(): shutdownEvent.set()
            await asyncDrainQueue(queue)
            await asyncCloseQueue(queue)

    async def _closeQueues(self) -> None:
        for _, client in self.clients.items():
            closeQueue(client.queue)

        closeQueue(self._inQueue)

        self._inQueue = None
        self._receiverTask = None

    async def _handleMessage(self, message: iMessage) -> None:
        clientId: str = message.ownerId
        if clientId not in self.clients:
            raise ProxyNotFoundException(clientId, f"Proxy not found: {type(message).__name__}")

        proxy: iProxy = self.clients[clientId]
        if isinstance(message, Handshake):
            trace(
                f"Handshake message recieved from [{clientId}]; "
                f"type: [{type(message).__name__}]", color="cyan",
            )
            message.payload = "ACKNOWLEDGED"
            await self._dispatch(clientId, message)
            proxy.beat(2.0)

        await proxy.push(message)

    async def _stopAsync(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> None:
        if len(self.clients) == 0 and self._receiverTask is None:
            return

        self.raiseEvent("ON_STOPPING")
        shutdownEvent: syncEvent = self._shutdownEvent

        try:
            if shutdownEvent is not None and not shutdownEvent.is_set():
                shutdownEvent.set()

            task = self._receiverTask

            if task is not None:
                try:
                    await task

                except (CancelledError, Exception):
                    pass

                finally:        
                    self._receiverTask = None
                    
            await to_thread(self._stopProcesses, timeout, forced)

        finally:
            self._closeQueues()
            self._shutdownEvent = None
            self.raiseEvent("ON_STOPPED")
    
    @property
    def clients(self) -> dict[str, iProxy]: 
        return self._clients
    
    @property
    def name(self) -> str:
        return self._name 
      
    def start(self, clientId: str, clientType: iClient, worker: Callable[..., Awaitable], *args, **kwargs) -> iProxy: 
        shutdownEvent: syncEvent = self._shutdownEvent
        sharedQueue: Queue = self._inQueue

        if shutdownEvent is None:
            shutdownEvent = Event()
            self._shutdownEvent = shutdownEvent
            trace("Created shutdown event")

        if sharedQueue is None:
            sharedQueue = Queue()
            self._inQueue = sharedQueue
            trace("Created shared queue")

        self._startReceiver()

        clientQueue = Queue()
        trace("Created client queue")

        proxy: iProxy | None = None
        try:
            if clientId in self.clients:
                warning(f"Proxy with id {clientId} already running...")
                return

            process: Process = self._createProcess(
                clientId, clientType, shutdownEvent, clientQueue, sharedQueue,
                *args, **kwargs,
            )
            process.start()

            proxy: iProxy = clientType.createProxy(
                clientId=clientId, process=process, outQueue=clientQueue
            )
            self.clients[clientId] = proxy
            return proxy

        except Exception as ex:
            self._resourceCleanup(clientId)
            raise

    def _startReceiver(self) -> None:
        receiverTask: Task = self._receiverTask
        shutdownEvent: syncEvent = self._shutdownEvent
        queue: Queue = self._inQueue

        if receiverTask is None or receiverTask.done():
            try:
                self.subscribe("MESSAGE_RECEIVED", self._handleMessage)
                receiverTask: Task = createTask(self._receiver)
                self._receiverTask = receiverTask

            except Exception as ex:
                trace("Failed to start", ex)
                cleanUpTask: dict[str, bool] = {
                    "receiverTask": False, "drainQueue": False,
                    "closeQueue": False, "shutdownEvent": False
                }

                try:
                    if receiverTask is not None and not receiverTask.done():
                        trace("Receiver task not yet done, canceling...")
                        receiverTask.cancel()
                        cleanUpTask["receiverTask"] = True

                    try:
                        trace("Draining queue...")
                        drainQueue(queue)
                        cleanUpTask["drainQueue"] = True

                    except Empty: pass

                    try:
                        trace("closing queue...")
                        closeQueue(queue)
                        cleanUpTask["closeQueue"] = True

                    except Exception: pass

                    if shutdownEvent is not None and not shutdownEvent.is_set():
                        trace("invoking shutdown...")
                        shutdownEvent.set()
                        cleanUpTask["shutdownEvent"] = True

                finally:
                    self._inQueue = None
                    self._shutdownEvent = None
                    self._receiverTask = None
                    trace(f"Cleaned up: {cleanUpTask}")

                raise

            return

        trace("Receiver task already started")
    
    def stop(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> None:
        if self._stopTask is not None and not self._stopTask.done(): 
            # guards existing stop task
            warning(f"{self.name} is already stopping...")
            return

        self._stopTask = createTask(self.stopAsync(timeout=timeout, forced=forced))
        def _onStopTaskDone(task: Task) -> None:
            try:
                task.result()
    
            except Exception as ex:  # noqa: BLE001
                task.get_loop().call_exception_handler(
                    {
                        "message": f"RelayManager '{self.name}' stopAsync failed",
                        "exception": ex, "task": task,
                    }
                )
    
            finally:
                if self._stopTask is task:
                    self._stopTask = None

        self._stopTask.add_done_callback(_onStopTaskDone)
    
# ==================================================================================
__all__ = ["RelayManager"]
