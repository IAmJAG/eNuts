# eNuts RelayManager shutdown and queue-consumer fix

Target repository: `IAmJAG/eNuts`
Target branch: `development`
Source checkpoint inspected: `7b096cf797e1e7f6860c7dadd0e343ff5a6b8653`

## Changes

1. `src/jAGFx/IPC/relay/__proxy.py`
   - Decorate `Proxy` with `@workflow()` to override the inherited `Relay` workflow metadata with an empty workflow list.
   - This prevents a Proxy watcher from independently reading the shared queue. `RelayManager._receiver()` becomes the only shared-queue consumer. The Client retains its inherited watcher for its private client queue.

2. `src/jAGFx/IPC/relay/__relay.py`
   - Catch `Exception`, not `BaseException`, inside the watch loop. `asyncio.CancelledError` must propagate rather than being swallowed and followed by another receive iteration.

3. `src/jAGFx/IPC/__relayManager.py`
   - Accept the application's `asyncio.Event` as `applicationShutdownEvent`, but continue creating and owning a separate `multiprocessing.Event` for child processes.
   - Watch the application event in the parent process. When it is set, the manager calls `stop()`; it never sets or clears the application's event.
   - Set the process-shared event synchronously in `stop()` before scheduling asynchronous cleanup.
   - Return the stop task and provide `WaitForShutdown()` so the application can wait for cleanup before quitting.
   - Use the Relay interface's `outQueue` for the Proxy-side client queue. Close that queue after its child process has been joined and before clearing the Proxy registry.

4. `src/jAGFx/types/interface/communication/__relayManager.py`
   - Update the manager contract for the awaitable shutdown operation and returned stop task.

5. `src/eNuts/application/__shell.py`
   - Pass the application's asyncio event to RelayManager as a parent-process lifecycle signal. The Shell only sets its own event during close; the manager observes it and signals its own process-shared event.
   - Expose `WaitForShutdown()` to delegate the wait to RelayManager.

6. `src/eNuts/apps/main.py`
   - Ensure the application event is set during all exit paths.
   - Await Shell/RelayManager shutdown before calling `app.quit()`.

## Shutdown direction

`Shell asyncio.Event` -> `RelayManager watcher` -> `RelayManager multiprocessing.Event` -> Client/Proxy process-side Relay loops.

There is no reverse propagation from the manager's multiprocessing event to the Shell's asyncio event.

## Apply

Extract this archive at the repository root, allowing the included `src/` paths to overwrite the corresponding files. Review the diff, run the project's normal checks, then run:

```powershell
py .\src\main.py --module eNuts --app apps.main
```

## Validation performed here

- Python `compileall` passed for the replacement source files.
- Runtime integration against the full application and its two recorded LOGS runs was not performed in this environment. Please verify startup, normal window close, and forced shutdown locally before pushing.
