## Overview & Design Context
Diagnostic TRACE instrumentation on `Streamer._handshake`, `Streamer._initialize`, and `Streamer._deviceStreamInitialized` to observe Handshake handling and `_initialize` scheduling without changing control flow.

* **Design Decision / Deviation Notes:** TRACE-only change for double `_initialize` investigation. No single-flight guard; scheduling behavior unchanged so the double-take remains observable.

---

## Classes

### `Streamer`
- **Purpose:** SCRCPY stream client process; handshake schedules `_initialize`.
- **Methods:**
  - `_initialize()` -> TRACE on ENTER (`id`, `self` object id, task name); deploys server, sockets, metadata.
  - `_handshake(message)` -> TRACE on ENTER (`msgId`, `payload`, task); TRACE when scheduling `_initialize` (`initTask` name, `msgId`).
  - `_deviceStreamInitialized(message)` -> TRACE on ENTER (`payload`, `msgId`); starts `_worker` on ECHO.

---

## Sample Usage

Run the app, select a device, and inspect `LOGS/emulator-*.log` and main log for TRACE lines tagged `_handshake`, `_initialize`, and `msgId` correlation.
