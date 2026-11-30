## Overview & Design Context
Heartbeat message used by out-of-process clients to report their liveness window to the parent.

* **Design Decision:** `ownerId` is left `None` in the constructor. `own()` / `ownDispatch` stamp the logical `CLIENT_ID` (the `clientId` passed to `ProcessHost.start`). Payload is the beat window in seconds. Parent applies a safety margin on expiry.

---

## Classes

### `Heartbeat`
- **Purpose:** Liveness signal from child to parent.
- **Methods:**
  - `__init__(beat=3.0, correlationId=None, messageId=None)` — ownerId=None until own(); payload=beat; isTerminal=True.

## Sample Usage

```python
from jAGFx.IPC.message import Heartbeat
from jAGFx.IPC.client import ownDispatch
await ownDispatch(outQueue, Heartbeat(beat=2.0))
```
