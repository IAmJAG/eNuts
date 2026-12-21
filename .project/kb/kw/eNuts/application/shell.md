# Shell — unified kw slice

## What it is
`Shell` (`iShell, ApplicationInformation`) is the eNuts main application shell. It owns UI composition (WorkSpace as central widget), window settings persistence/restore, and the IPC `RelayManager` host for process-hosted clients.

## What it does
- `InitializeUI()` — installs `WorkSpace` as central widget; constructs `RelayManager("eNutsRelays")` (owns its own `multiprocessing.Event`); starts ROOT client.
- `InitializeServices()` — constructs `eNutsServices("eNutsRelays")`.
- `InitializeSettings()` / `RestoreWindowsState()` — QSettings lifecycle for geometry/window state.
- `saveWindowState()` / `restoreWindowsState()` — persist/restore geometry and window state; invalid `windowState` logged as warning.
- `closeEvent(event)` — saves state, sets `_shutdownEvent`, calls `relayManager.stop()`.
- `WaitForShutdown()` — awaits `iRelayManager.WaitForShutdown()`.
- `services` / `settings` properties expose the service container and settings store.

## How to use it
Instantiate as the main-window shell; call `InitializeUI → InitializeServices → InitializeSettings → RestoreWindowsState` at startup. Access via `shell.services` and `shell.settings`; `saveWindowState` on `closeEvent`; `WaitForShutdown` at teardown.

## Verification
- **Status:** verified (.src/ and .docs/ are complementary; no contradiction)
- **Code anchor:** file:src/eNuts/application/__shell.py#L21 (class Shell), line 23 (InitializeUI), line 83 (services), line 88 (settings), line 95 (closeEvent)
- **Doc anchor:** slice:.docs/eNuts/application/shell/shell.md#L2 (overview), line 13 (InitializeUI/RelayManager), line 18 (settings QSettings)

## Contracts / Invariants
- Initialization methods are `@workflowMethod` and log ENTER/EXIT.
- `saveWindowState` handles `QByteArray`, `bytes`, and `QRect` geometry forms.
- `closeEvent` saves state and signals shutdown before delegating to `super().closeEvent()`.
