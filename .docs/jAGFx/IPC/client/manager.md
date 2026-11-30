## Overview & Design Context
Child-side watcher and ownership helpers for ProcessHost workers.

**Location:** `src/jAGFx/IPC/client/__manager.py`

* **Design Decision:** `CLIENT_ID` is the logical client key used as `message.ownerId`. Prefer the explicit `clientId` argument from `ProcessHost` (forwarded by domain workers). PID string fallback is last resort only.

---

## Functions

### `watcher(shutdownEvent, inQueue, outQueue, messageHandler, theWatch=None, clientId=None)`
- **Arguments:** queues/events as usual; `clientId` (str | None) — logical name from `ProcessHost.start`.
- **Behavior:** Sets global `CLIENT_ID`, starts the watch loop, sends `Handshake` via `ownDispatch`, on exit sends `Terminate`.

### `own(msg)`
- Stamps `msg.messageId` and `msg.ownerId = CLIENT_ID`.

### `ownDispatch(outQueue, msg)`
- `own` then put on `outQueue`.

### `beat(shutdownEvent, queue)`
- Periodic `Heartbeat` via `ownDispatch`.

## Constants

### `CLIENT_ID`
- **Type:** `str | None`
- **Description:** Logical client id for this child process; equals the `clientId` passed to `ProcessHost.start` when workers forward it.
