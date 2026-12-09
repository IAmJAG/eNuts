## Overview & Design Context
Diagnostic TRACE on `Proxy._handshake` before ACK mutation and on ACK dispatch.

* **Design Decision / Deviation Notes:** TRACE-only; payload still set to `"ACKNOWLEDGED"` and message is re-dispatched unchanged aside from payload.

---

## Classes

### `Proxy`
- **Methods:**
  - `_handshake(message)` -> TRACE ENTER (`msgId`, payload_before); set payload; TRACE dispatch ACK; `dispatch(message)`.
