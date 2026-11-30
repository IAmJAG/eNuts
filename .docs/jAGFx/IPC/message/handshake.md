## Overview & Design Context
Handshake message sent by a child after `watcher` starts so the parent can ACK and begin beat tracking.

* **Design Decision:** `ownerId` is not set in the constructor. `own()` / `ownDispatch` stamp the logical `CLIENT_ID` (the `clientId` passed to `ProcessHost.start`). OS PID is never used as the routing key.

---

## Classes

### `Handshake`
- **Purpose:** Initial child→parent greeting.
- **Methods:**
  - `__init__(correlationId=None, messageId=None)` — ownerId=None until own(); isTerminal=True.

## Sample Usage

```python
from jAGFx.IPC.message import Handshake
from jAGFx.IPC.client import ownDispatch
await ownDispatch(outQueue, Handshake())
```
