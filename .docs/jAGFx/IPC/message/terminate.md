## Overview & Design Context
Terminal message sent when a child watcher exits (normal or exceptional).

* **Design Decision:** `ownerId` stamped by `own()` to logical `CLIENT_ID`, not OS PID.
* **Payload:** Optional `ErrorPayload` only. A live `BaseException` passed as `error=` is converted via `errorPayloadFromException` before `Queue.put` (same pickling rule as `Error`).

---

## Classes

### `Terminate`
- **Purpose:** Signal child exit to parent.
- **Methods:**
  - `__init__(correlationId=None, messageId=None, isTerminal=False, error=None)` — `error` may be `None`, `ErrorPayload`, or `BaseException`; payload on the wire is `ErrorPayload | None`.
