## Overview & Design Context
Diagnostic TRACE on Client handshake path: `processEntry` construction, `startup` Handshake dispatch, and `Client._handshake`.

* **Design Decision / Deviation Notes:** TRACE-only; no behavioral change.

---

## Classes

### `Client`
- **Methods:**
  - `processEntry(...)` -> TRACE before/after client construction (`class`, `id`, `id(client)`).
  - `startup(watch)` -> TRACE before dispatching Handshake (`msgId`, `payload`).
  - `_handshake(message)` -> TRACE ENTER (`msgId`, `payload`).
