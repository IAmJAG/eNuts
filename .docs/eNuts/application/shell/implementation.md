# Implementation Details

## 1. Architecture Overview
`Shell` → `RelayManager` (process-hosted clients) → WorkSpace / pages.

`RelayManager` owns a `multiprocessing.Event` for child-process shutdown. The application `asyncio.Event` remains on `ApplicationInformation` / `Shell` for main-loop exit only.

## 2. Directory & Module Mapping
| Source Path | Documentation Path | Primary Responsibility |
| :--- | :--- | :--- |
| `src/eNuts/application/__shell.py` | `.docs/eNuts/application/shell/shell.md` | Shell wiring + RelayManager start |
| `src/jAGFx/IPC/__relayManager.py` | `.docs/jAGFx/IPC/` | Process relay / shared queues / mp shutdown event |
| `src/eNuts/UI/pages/__kgRecorder.py` | `.docs/eNuts/UI/pages/kgRecorderPage.md` | Recorder page |

## 3. Core Workflows & Data Flow
1. `InitializeUI` → `RelayManager("eNutsRelays")` (creates mp.Event internally) → `start(ROOT, Client)`.
2. `WorkSpace` central widget → pages registered.
3. `closeEvent` → `_shutdownEvent.set()` (asyncio) + `relayManager.stop()` (signals mp.Event to children).
