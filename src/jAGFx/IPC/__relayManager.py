# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import AbstractEventLoop, CancelledError, Task, get_running_loop, to_thread
from collections.abc import Awaitable, Callable
from inspect import iscoroutinefunction
from multiprocessing import Event, Process, Queue
from multiprocessing.synchronize import Event as syncEvent
from queue import Empty
from threading import RLock
from typing import Any, overload

# ==================================================================================
from jAGFx.services import (
    C_DEFAULT_STOP_TIMEOUT,
    Subscription,
    processEntry,
)
from utilities import createTask

# ==================================================================================
from ..types.interface.communication import iProcessHost
from ..types.interface.communication.messages import iMessage
from ..types.interface.communication.relay import iClient, iProxy
from .__exceptions import ProxyNotFoundException
from .__helper import asyncCloseQueue, asyncDrainQueue, closeQueue, drainQueue
from .message import Handshake
from .relay import Proxy

# ==================================================================================
Handler: type = Callable[[iMessage, syncEvent, Queue], Awaitable]
# ==================================================================================

# ==================================================================================
class ProcessHost(Subscription, iProcessHost):
    def __init__(self, name: str) -> None:
        self._clients: dict[str, iProxy] = dict[str, iProxy]()

        self._inQueue: Queue | None = None
        
        self._receiverTask: Task | None = None
        self._name: str = name

        self._shutdownEvent: syncEvent | None = None   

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
            if clientId in self.proxies:
                warning(f"Proxy with id {clientId} already running...")
                return

            process: Process = self._startProcess(
                worker,
                clientId,
                shutdownEvent,
                clientQueue,
                sharedQueue,
                *args,
                **kwargs,
            )
            proxy: iProxy = clientType.createProxy(
                clientId=clientId, process=process, outQueue=clientQueue
            )
            self.proxies[clientId] = proxy
            return proxy

        except Exception as ex:
            self._resourceCleanup(
                proxy.identity if client else clientId, sharedQueue, clientQueue
            )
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
        
    def stop(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> None: ...
    
class ProcessHost(AsyncProcess, iProcessHost):
    def __init__(self, name: str | None = None) -> None:
        AsyncProcess.__init__(self, work=None, name=name)

        # Parent -> one client. That client's inbound.
        self._outQueues: dict[str, Queue] = {}

        # Clients -> parent. One shared inbound.
        self._inQueue: Queue | None = None
        self._receiverTask: Task | None = None

        self._stopTask: Task | None = None

        self._lock: RLock = RLock()
        self._proxies: dict[str, iProxy] = dict[str, Proxy]()

        self._loop: AbstractEventLoop | None = None

    @property
    def proxies(self) -> dict[str, iProxy]:
        with self._lock:
            return self._proxies

    async def waitStopped(self) -> None:
        task = self._stopTask
        if task is not None:
            await task

    async def stopAsync(
        self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False
    ) -> None:
        if not self._proxies and self._receiverTask is None:
            return

        self.raiseEvent("ON_STOPPING")
        shutdownEvent: syncEvent | None = self._shutdownEvent

        try:
            if shutdownEvent is not None and not shutdownEvent.is_set():
                shutdownEvent.set()

            await self._finishReceiver()
            await to_thread(self._stopProcesses, timeout, forced)

        finally:
            self._closeQueues()
            self._shutdownEvent = None
            self.raiseEvent("ON_STOPPED")

    async def _receiver(self, shutdownEvent: syncEvent, queue: Queue) -> None:
        try:

            def isShuttingdown() -> bool: ...

            isShuttingdown = shutdownEvent.is_set

            while not isShuttingdown():
                try:
                    msg: iMessage = await to_thread(queue.get, True, 0.1)

                except Empty:
                    continue

                self.raiseEvent("MESSAGE_RECEIVED", message=msg)

        except Exception:
            await self.stopAsync(forced=True)
            raise

        finally:
            # Ensure shutdown event is set/triggered
            if not isShuttingdown():
                shutdownEvent.set()
            await asyncDrainQueue(queue)
            await asyncCloseQueue(queue)

    async def _finishReceiver(self) -> None:
        task = self._receiverTask
        if task is None:
            return

        try:
            await task

        except (CancelledError, Exception):  # noqa: BLE001, S110
            pass

        self._receiverTask = None

    async def _dispatch(self, clientId: str, msg: Any) -> None:
        queue = self._outQueues.get(clientId)
        if queue is None:
            warning("Proxy queues not found")
            return

        queue.put(msg)

    def start(
        self, worker: Callable[..., Awaitable], proxyType: iProxy, clientId: str, handler: Handler,
        *args, **kwargs,
    ) -> iProxy:
        if not iscoroutinefunction(worker):
            raise ValueError("worker must be a coroutine")

        shutdownEvent: syncEvent | None = self._shutdownEvent
        sharedQueue: Queue | None = self._inQueue

        if shutdownEvent is None:
            shutdownEvent = Event()
            self._shutdownEvent = shutdownEvent
            trace("Created shutdown event")

        if sharedQueue is None:
            sharedQueue = Queue()
            self._inQueue = sharedQueue
            trace("Created shared queue")

        # creates main receiver task, returns immedieately if already started
        self._startReceiver(shutdownEvent, sharedQueue)

        clientQueue = Queue()
        trace("Created client queue")

        proxy: iProxy | None = None
        try:
            if clientId in self.proxies:
                warning(f"Proxy with id {clientId} already running...")
                return

            process: Process = self._startProcess(
                worker,
                clientId,
                shutdownEvent,
                clientQueue,
                sharedQueue,
                handler,
                *args,
                **kwargs,
            )
            proxy: iProxy = proxyType(
                clientId=clientId, process=process, outQueue=clientQueue
            )
            self.proxies[clientId] = proxy
            return proxy

        except Exception as ex:
            self._resourceCleanup(
                proxy.identity if client else clientId, sharedQueue, clientQueue
            )
            raise

    def running(self, clientId: str | None = None) -> bool:
        if clientId is not None:
            proxy = self.proxies.get(clientId)
            process = proxy.process if proxy is not None else None
            return process is not None and process.is_alive()

        return (
            self._shutdownEvent is not None
            and not self._shutdownEvent.is_set()
            and len(self._proxies) > 0
        )

    def stop(
        self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False
    ) -> None:
        if self._stopTask is not None and not self._stopTask.done():
            return

        try:
            loop = get_running_loop()

        except RuntimeError:
            self._stopSync(timeout=timeout, forced=forced)
            return

        self._stopTask = loop.create_task(
            self.stopAsync(timeout=timeout, forced=forced)
        )
        self._stopTask.add_done_callback(self._onStopTaskDone)

    def _resourceCleanup(
        self, clientId: str, sharedQueue: Queue, clientQueue: Queue
    ) -> None:
        try:
            drainQueue(clientQueue)
            closeQueue(clientQueue)

        except Exception:  # noqa: BLE001, S110
            pass

        self._outQueues.pop(clientId, None)
        proxy: iProxy = self.proxies.pop(clientId, None)
        if proxy is not None:
            process: Process | None = proxy.process

            if process is not None:
                if process.is_alive():
                    process.terminate()
                    process.join()

                process.close()

        if not self.proxies:
            if self._shutdownEvent is not None and not self._shutdownEvent.is_set():
                self._shutdownEvent.set()

            task = self._receiverTask
            self._receiverTask = None

            if task is not None and not task.done():
                task.cancel()

            try:
                drainQueue(sharedQueue)

            finally:
                closeQueue(sharedQueue)

            self._inQueue = None
            self._shutdownEvent = None

    async def _handleMessage(self, message: iMessage) -> None:
        clientId: str = message.ownerId
        if clientId not in self.proxies:
            raise ProxyNotFoundException(
                clientId, f"Proxy not found: {type(message).__name__}"
            )

        proxy: iProxy = self.proxies[clientId]
        if isinstance(message, Handshake):
            trace(
                f"Handshake message recieved from [{clientId}]; type: [{type(message).__name__}]",
                color="cyan",
            )
            message.payload = "ACKNOWLEDGED"
            await self._dispatch(clientId, message)
            proxy.beat(2.0)

        await proxy.push(message)

    def _startProcess(
        self,
        _worker: Callable[..., Awaitable],
        clientId: str,
        shutdownEvent: syncEvent,
        clientQueue: Queue,
        sharedQueue: Queue,
        handler: Handler,
        *args,
        **kwargs,
    ) -> Process:
        async def worker(self, shutdownEvent, *args, **kwargs): ...

        worker: Callable[..., Awaitable] = _worker

        # clientId is passed positionally so workers (streamStarter, deviceDiscovery)
        # receive the logical name and forward it to watcher(..., clientId=...).
        process = Process(
            target=processEntry,
            args=(
                worker,
                (shutdownEvent, clientQueue, sharedQueue, handler, clientId) + args,
                kwargs,
            ),
            daemon=True,
            name=clientId,
        )
        process.start()
        self._outQueues[clientId] = clientQueue
        return process

    def _startReceiver(self, shutdownEvent: syncEvent, queue: Queue) -> None:
        receiverTask: Task = self._receiverTask
        if receiverTask is None or receiverTask.done():
            try:
                self.subscribe("MESSAGE_RECEIVED", self._handleMessage)
                receiverTask: Task = createTask(self._receiver, shutdownEvent, queue)
                self._receiverTask = receiverTask

            except Exception as ex:
                trace("Failed to start", ex)
                cleanUpTask: dict[str, bool] = {
                    "receiverTask": False,
                    "drainQueue": False,
                    "closeQueue": False,
                    "shutdownEvent": False,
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

                    except Empty:
                        pass

                    try:
                        trace("closing queue...")
                        closeQueue(queue)
                        cleanUpTask["closeQueue"] = True

                    except Exception:  # noqa: BLE001, S110
                        pass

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

    def _stopSync(
        self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False
    ) -> None:
        if not self._proxies and self._receiverTask is None:
            return

        self.raiseEvent("ON_STOPPING")

        try:
            if self._shutdownEvent is not None:
                self._shutdownEvent.set()

            if self._receiverTask is not None and not self._receiverTask.done():
                self._receiverTask.cancel()

            self._stopProcesses(timeout, forced)

        finally:
            self._closeQueues()
            self._shutdownEvent = None
            self.raiseEvent("ON_STOPPED")

    def _getProcessByClientId(self, clientId: str) -> Process | None:
        proxy = self.proxies.get(clientId)
        if proxy is None:
            return None
        return proxy.process

    def _stopProcesses(self, timeout: float, forced: bool) -> None:
        for clientId in list(self._proxies.keys()):
            process = self._getProcessByClientId(clientId)
            if process is None:
                continue

            if process.is_alive():
                if forced:
                    process.terminate()

                process.join(timeout)

                if process.is_alive():
                    process.terminate()
                    process.join(timeout)

                if process.is_alive():
                    process.kill()
                    process.join(1.0)

            process.close()

        self._proxies.clear()

    def _onStopTaskDone(self, task: Task) -> None:
        try:
            task.result()

        except Exception as ex:  # noqa: BLE001
            task.get_loop().call_exception_handler(
                {
                    "message": f"ProcessHost '{self.name}' stopAsync failed",
                    "exception": ex,
                    "task": task,
                }
            )

        finally:
            if self._stopTask is task:
                self._stopTask = None

    def _closeQueues(self) -> None:
        queues: list[Queue] = list(self._outQueues.values())
        for lQueue in queues:
            try:
                closeQueue(lQueue)

            except Exception:  # noqa: BLE001, S110
                pass

        self._outQueues.clear()

        try:
            closeQueue(self._inQueue)

        except Exception:  # noqa: BLE001, S110
            pass

        self._inQueue = None
        self._receiverTask = None


# ==================================================================================
__all__ = ["ProcessHost"]
