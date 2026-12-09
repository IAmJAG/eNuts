## Overview & Design Context
Diagnostic TRACE on Handshake receive/dispatch and on workflow method `_` ENTER/EXIT.

* **Design Decision / Deviation Notes:** TRACE-only for double-take investigation.

---

## Classes

### `Relay`
- **Methods:**
  - `receive(message)` -> existing debug; TRACE when type is Handshake (`msgId`, `payload`, handler).
  - `dispatch(message)` -> existing debug; TRACE when type is Handshake (`msgId`, `payload`).
  - `_(self)` workflow -> TRACE ENTER/EXIT around `startup(_theWatch)`.
