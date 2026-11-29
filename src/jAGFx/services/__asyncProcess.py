# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import AbstractEventLoop, Task, get_running_loop, to_thread
from asyncio import run as asyncioRun
from collections.abc import Awaitable, Callable
from inspect import iscoroutinefunction
from multiprocessing import Event, Process
from multiprocessing.synchronize import Event as SyncEvent
from os import environ
from threading import current_thread
from typing import Any

# ==================================================================================
from jAGFx.logging import (
    VERBOSE,
    addFileHandler,
    setupLogging,
    stopLogging,
    suppressedLogger,
)
from jAGFx.logging import verbose as _verbose
from jAGFx.names import getRandomName
from utilities import THIRD_PARTY_LOG_LEVEL, THIRD_PARTY_LOGGERS

# ==================================================================================
from ..globals.services import C_DEFAULT_STOP_TIMEOUT, LOG_LEVEL
from ..types.interface.services import iService
from .__subscription import Subscription


# ==================================================================================
def processEntry(func: Callable[..., Awaitable], args, kwargs, logName: str | None = None) -> None:
    # Child processes (spawn) do not re-execute main.py, so the monkey-patch
    # that installs trace/verbose/etc. as builtins never runs. Apply it here
    # before any worker code can call those names.
    import __monkeyPatch

    async def _runner(_logName: str | None = None, *_args, **_kwargs) -> None:
        # Intentionally left as a stub for IntelliSense / type-checker signature
        def work(*a, **k):...
        work: Callable[..., Awaitable] = func

        # Configure logging (console + shared file if parent exported the name)
        _logName = _logName or f"service_{current_thread().ident!s}"

        setupLogging("", 0)
        suppressedLogger(THIRD_PARTY_LOGGERS, THIRD_PARTY_LOG_LEVEL)

        # Parent-exported shared log (optional)
        shared = environ.get("ENUTS_LOG_NAME")
        if shared:
            addFileHandler(shared, 0)

        addFileHandler(_logName, 0)

        # Probe: proves the child logger + file handler are live
        _verbose(f"processEntry logging ready name={_logName}")

        try:
            await work(*_args, **_kwargs)
        finally:
            stopLogging()

    try:
        asyncioRun(_runner(logName, *args, **kwargs))
    finally:
        stopLogging()

async def _noop(*args, **kwargs): ...

# ==================================================================================
class AsyncProcess(Subscription, iService):
    def __init__(self, work: Callable[..., Awaitable], name: str | None = None) -> None:
        super().__init__()
        if work is None or not iscoroutinefunction(work):            
            work: Callable[..., Awaitable] = _noop     

        self._work: Callable[..., Awaitable] = work
        
        self._process: Process | None = None
        self._shutdownEvent: SyncEvent | None = None

        self._name: str = name or getRandomName()

    @property
    def name(self) -> str:
        return self._name

    @property
    def isRunning(self) -> bool:
        return self.running()

    def running(self) -> bool:
        return self._process is not None and self._process.is_alive()

    # Intentionally left as a stub for IntelliSense / type-checker signature
    async def _work(self, shutdownEvent: SyncEvent, *args, **kwargs): ...

    def _assertStartReady(self) -> None:
        if self._process is not None:
            if self._process.is_alive():
                message: str = f"Service '{self._name}' is already running."
                raise RuntimeError(message)
            
            self._process.close()
            self._process = None
            self._shutdownEvent = None

    def _assertStopReady(self) -> None:        
        if self._process is None:
            message = f"Service '{self._name}' is not running."
            raise RuntimeError(message)

    async def _asyncStop(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> None:        
        if self._shutdownEvent is not None: 
            self._shutdownEvent.set()
        
        process = self._process
        if process is None: return

        if process.is_alive():
            if forced:
                process.terminate()

            await to_thread(process.join, timeout)

            if process.is_alive():
                process.kill()
                await to_thread(process.join, 1.0)

        process.close()
        self._process = None
        self._shutdownEvent = None

    def _syncStop(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> None:
        try:
            if self._shutdownEvent is not None:
                self._shutdownEvent.set()

            process = self._process
            if process is not None:
                if not forced:
                    process.join(timeout)

                if process.is_alive():
                    process.terminate()
                    process.join(timeout)

                    if process.is_alive():
                        process.kill()
                        process.join(1.0)

                process.close()

        except Exception:  # noqa: TRY203
            raise

    def stop(self, timeout: float = C_DEFAULT_STOP_TIMEOUT, forced: bool = False) -> None:
        self._assertStopReady()
        self.raiseEvent("ON_STOPPING")

        try:
            loop: AbstractEventLoop = get_running_loop()

        except RuntimeError:
            self._syncStop(timeout=timeout, forced=forced)
            return

        task: Task = loop.create_task(
            self._syncStop(timeout=timeout, forced=forced)
        )

        def _onDone(t: Task) -> None:
            self.raiseEvent("ON_STOPPED")

        task.add_done_callback(logTaskException)
        task.add_done_callback(_onDone)

    def start(self, *args, **kwargs) -> None:
        self._assertStartReady()

        self.raiseEvent("ON_STARTING")
        shutdownEvent: SyncEvent = Event()
        name: str = self._name
        
        # Intentionally left as a stub for IntelliSense / type-checker signature
        async def work(shutdownEvent: SyncEvent, *args, **kwargs): ...
        work: Callable[..., Awaitable] = self._work

        process = Process(
            target=processEntry,
            args=(work, (shutdownEvent,) + args, kwargs, name),
            daemon=True, name=name,
        )
        process.start()

        self._process = process
        self._shutdownEvent = shutdownEvent

# ==================================================================================
__all__ = ["C_DEFAULT_STOP_TIMEOUT", "AsyncProcess", "processEntry"]
