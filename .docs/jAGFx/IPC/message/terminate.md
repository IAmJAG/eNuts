## Overview & Design Context
Terminal message sent when a child watcher exits (normal or exceptional).

* **Design Decision:** `ownerId` stamped by `own()` to logical `CLIENT_ID`, not OS PID. Payload may carry the exit error.

---

## Classes

### `Terminate`
- **Purpose:** Signal child exit to parent.
- **Methods:**
  - `__init__(correlationId=None, messageId=None, isTerminal=False, error=None)` — ownerId=None until own(); payload=error.
