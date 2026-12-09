## Overview & Design Context
Diagnostic TRACE when `RelayManager._handleMessage` routes a Handshake to a proxy.

* **Design Decision / Deviation Notes:** TRACE-only.

---

## Classes

### `RelayManager`
- **Methods:**
  - `_handleMessage(message)` -> TRACE for Handshake (`ownerId`, `msgId`, `payload`) before proxy.receive.
