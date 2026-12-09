# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import CancelledError, Task, to_thread
from asyncio import Event as asyncEvent
from multiprocessing import Event, Process, Queue
from multiprocessing.synchronize import Event as syncEvent
from queue import Empty

# ==================================================================================
from jAGFx.services import C_DEFAULT_STOP_TIMEOUT, Subscription

# ==================================================================================
from ..types.interface.communication import iRelayManager
from ..types.interface.communication.messages import iMessage
from ..types.interface.communication.relay import iClient, iProxy
from .__exceptions import ProxyNotFoundException
from .__helper import (
    asyncCloseQueue,
    asyncDrainQueue,
    asyncTotalClose,
    closeQueue,
    drainQueue,
)
from .message import Handshake
from .relay import clearProxyHandlers


# ==================================================================================
class RelayManager(Subscription, iRelayManager):
    def __init__(self, name: str, applicationShutdownEvent: asyncEvent | None = None) -> None:
        super().__init__()
        debug(f"[{type(self).__name__}] initialize start", color="blue")
        self._clients: dict[str, iProxy] = dict[str, iProxy]()

        self._inQueue: Queue = Queue()

        self._receiverTask: Task | None = None
        self._name: str = name

        self._applicationShutdownEvent: asyncEvent | None = applicationShutdownEvent        
        self._shutdownEvent: syncEvent = Event()

        self._stopTask: Task | None = None
        debug(f"[{type(self).__name__}] initialize done", color="blue")

    async def _stopAsync(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> None:
        if not self._clients and self._receiverTask is None: return

        self.raiseEvent("ON_STOPPING")
        shutdownEvent: syncEvent | None = self._shutdownEvent
        try:
            if shutdownEvent is not None and not shutdownEvent.is_set():
                shutdownEvent.set()

            task: Task | None = self._receiverTask
            if task is not None:
                try:
                    await task

                except (CancelledError, Exception):  # noqa: BLE001, S110
                    pass

            await self._stopProcesses(timeout, forced)

        finally:
            self._shutdownEvent = None
            await self._closeQueues()
            self.raiseEvent("ON_STOPPED")

    async def _stopProcesses(self, timeout: float, forced: bool) -> None:
        for client in self.clients.values():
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

            closeQueue(client.outQueue)
            process.close()
            clearProxyHandlers(client.clientId)
        self.clients.clear()

    def _resourceCleanup(self, clientId: str) -> None:
        proxy: iProxy = self.clients.pop(clientId, None)
        clearProxyHandlers(clientId)
        if proxy is not None:
            process: Process | None = proxy.process

            clientQueue: Queue = proxy.outQueue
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
            self, clientId: str, clientType: type[iClient], shutdownEvent: syncEvent,
            clientQueue: Queue, sharedQueue: Queue, *args, **kwargs,
        ) -> Process:
        debug(f"Spawning process -> target: {clientType.processEntry.__name__}", color="blue")
        process: Process = Process(
            target=clientType.processEntry,
            args=(clientId, shutdownEvent, clientQueue, sharedQueue) + args,
            kwargs=kwargs, daemon=True, name=clientId,
        )
        return process

    async def _receiver(self) -> None:
        try:
            queue: Queue = self._inQueue
            shutdownEvent: syncEvent = self._shutdownEvent

            # for intillisense and mostly caching the method
            def isShuttingdown() -> bool: ...
            isShuttingdown = shutdownEvent.is_set

            while not isShuttingdown():
                try:
                    message: iMessage = await to_thread(queue.get, True, 0.1)

                except Empty:
                    continue

                await self._handleMessage(message)

        except Exception:
            self.stop(forced=True)
            raise

        finally:            
            if not isShuttingdown(): 
                shutdownEvent.set()

            await asyncDrainQueue(queue)
            await asyncCloseQueue(queue)

    async def _closeQueues(self) -> None:
        for client in self.clients.values():
            closeQueue(client.outQueue)

        closeQueue(self._inQueue)

        self._inQueue = None
        self._receiverTask = None

    async def _handleMessage(self, message: iMessage) -> None:
        clientId: str = message.ownerId
        if type(message).__name__ == "Handshake":
            trace(
                f"RelayManager._handleMessage Handshake ownerId={clientId!r} "
                f"msgId={message.messageId!s} payload={message.payload!r}"
            )
        if clientId not in self.clients:
            # Startup race (message arrived before clients registration) or
            # late message after proxy cleanup during shutdown. Do not tear
            # down the receiver for a single orphaned message.
            warning(
                f"Proxy not found for clientId={clientId!r} "
                f"message={type(message).__name__}; dropping"
            )
            return

        proxy: iProxy = self.clients[clientId]
        await proxy.receive(message)
    
    @property
    def clients(self) -> dict[str, iProxy]:
        return self._clients

    @property
    def name(self) -> str:
        return self._name

    def start(self, clientId: str, clientType: iClient, *args, **kwargs) -> iProxy:
        applicationShutdownEvent: asyncEvent | None = self._applicationShutdownEvent
        if applicationShutdownEvent is not None and applicationShutdownEvent.is_set():
            raise RuntimeError(f"Cannot start '{self.name}' after application shutdown has begun.")

        shutdownEvent: syncEvent | None = self._shutdownEvent
        sharedQueue: Queue = self._inQueue

        # Guard only. Already initialized at __init__
        if shutdownEvent is None:
            shutdownEvent = Event()
            self._shutdownEvent = shutdownEvent
            debug("Created shutdown event", color="blue")

        # Guard only. Already initialized at __init__
        if sharedQueue is None:
            sharedQueue = Queue()
            self._inQueue = sharedQueue
            debug("Created shared queue", color="blue")

        self._startReceiver()

        clientQueue = Queue()
        debug("Created client queue", color="blue")

        proxy: iProxy | None = None
        try:
            if clientId in self.clients:
                warning(f"Proxy with id {clientId} already running...")
                return

            process: Process = self._createProcess(
                clientId=clientId, clientType=clientType, shutdownEvent=shutdownEvent,
                clientQueue=clientQueue, sharedQueue=sharedQueue,
                args=args, kwargs=kwargs,
            )
            # Register proxy BEFORE process.start() so any Handshake/Heartbeat
            # emitted by the child is routable (eliminates ProxyNotFound race).
            proxy = clientType.createProxy(
                clientId=clientId, process=process, shutdownEvent=shutdownEvent,
                inQueue=clientQueue, outQueue=sharedQueue
            )
            self.clients[clientId] = proxy
            process.start()
            debug(f"Process spawned/started: [{process.ident}] ", color="blue")
            return proxy

        except Exception:
            self._resourceCleanup(clientId)
            raise

    def _startReceiver(self) -> None:
        receiverTask: Task = self._receiverTask

        if receiverTask is None or receiverTask.done():            
            shutdownEvent: syncEvent = self._shutdownEvent            

            try:                
                receiverTask: Task = createTask(self._receiver)
                self._receiverTask = receiverTask

            except Exception as ex:
                debug("Failed to start", ex)
                cleanUpTask: dict[str, bool] = {
                    "receiverTask": False, "closeQueue": False,
                    "shutdownEvent": False
                }

                try:
                    if receiverTask is not None and not receiverTask.done():
                        debug("Receiver task not yet done, canceling...")
                        receiverTask.cancel()
                        cleanUpTask["receiverTask"] = True

                    queue: Queue = self._inQueue
                    try:
                        debug("Draining queue...")
                        asyncTotalClose(queue)
                        cleanUpTask["closeQueue"] = True

                    except Exception: pass  # noqa: BLE001, S110

                    if shutdownEvent is not None and not shutdownEvent.is_set():
                        debug("invoking shutdown...")
                        shutdownEvent.set()
                        cleanUpTask["shutdownEvent"] = True

                finally:
                    self._inQueue = None
                    self._shutdownEvent = None
                    self._receiverTask = None
                    debug(f"Cleaned up: {cleanUpTask}")

                raise

            return

        verbose("Receiver task already started")

    def _onStopTaskDone(self, task: Task) -> None:
        try:
            task.result()

        except CancelledError:
            pass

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

    def stop(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> Task | None:
        # Signal child processes synchronously before scheduling asynchronous cleanup.
        shutdownEvent: syncEvent | None = self._shutdownEvent
        if shutdownEvent is not None and not shutdownEvent.is_set():
            shutdownEvent.set()

        if self._stopTask is not None and not self._stopTask.done():
            warning(f"{self.name} is already stopping...")
            return self._stopTask

        if not self._clients and self._receiverTask is None:
            return None

        self._stopTask = createTask(self._stopAsync, timeout=timeout, forced=forced)
        self._stopTask.add_done_callback(self._onStopTaskDone)
        return self._stopTask

    async def WaitForShutdown(self) -> None:
        event: asyncEvent | None = self._applicationShutdownEvent
        if event is not None:
            await event.wait()

        stopTask: Task | None = self.stop()
        if stopTask is not None:
            await stopTask

# ==================================================================================
__all__ = ["RelayManager"]
