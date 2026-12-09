## Overview & Design Context
Diagnostic TRACE on `getStreamer` to record whether a Streamer client is already present and when a new process is started.

* **Design Decision / Deviation Notes:** TRACE-only; start/return semantics unchanged.

---

## Classes

### `eNutsServices`
- **Methods:**
  - `getStreamer(clientId, cfg)` -> TRACE `alreadyInClients` and client key list; TRACE when calling `start(..., Streamer, ...)`.
