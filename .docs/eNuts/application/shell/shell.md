## Overview & Design Context
`Shell` is the ENUTS main-window application layer. It owns UI composition (WorkSpace as central widget), window settings, and the IPC `RelayManager` used for process-hosted clients (ROOT client and others).

* **Design Decision / Deviation Notes:** `RelayManager` creates and owns its own `multiprocessing.Event` for cross-process shutdown signalling. The application-level `asyncio.Event` (`_shutdownEvent`) is used only for the main-process lifecycle (`closeEvent` / `await shutdownEvent.wait()` in apps/main). Do not pass the asyncio event into `RelayManager`.

---

## Classes

### `Shell`
- **Purpose:** Application shell: settings, window state, IPC relay host.
- **Methods:**
  - `InitializeUI()` — install WorkSpace, construct `RelayManager("eNutsRelays")` (no event arg), start ROOT client.
  - `InitializeSettings()` / `RestoreWindowsState()` — QSettings lifecycle.
  - `saveWindowState()` / `restoreWindowsState()` — geometry and window state.
  - `closeEvent(event)` — save state, set application `_shutdownEvent`, call `relayManager.stop()`.
- **Properties:**
  - `settings` — `QSettings`.
  - `_relayManager` — `iRelayManager` instance.

## Sample Usage

```python
# ENUTSWindow(Shell) constructs RelayManager during workflow InitializeUI:
#   relayManager = RelayManager("eNutsRelays")  # owns mp.Event
#   relayManager.start(clientId="ROOT", clientType=Client)
```
