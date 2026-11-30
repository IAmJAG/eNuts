## Overview & Design Context
Informational message from child to parent.

* **Design Decision:** `ownerId` stamped by `own()` to logical `CLIENT_ID`, not OS PID.

---

## Classes

### `Information`
- **Purpose:** Carry a string status/log line to the parent.
- **Methods:**
  - `__init__(message, correlationId, messageId)` — ownerId=None until own(); payload=message; isTerminal=True.
