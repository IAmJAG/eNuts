## Overview & Design Context
`RelayManager` owns the shared inbound queue, child process lifecycle, and proxy registry for IPC relays.

* **Design Decision / Deviation Notes:** Proxy is registered in `self.clients` *before* `process.start()` so Handshake/Heartbeat from the child cannot race the registry. Orphan messages for unknown `clientId` are logged and dropped instead of raising `ProxyNotFoundException` (avoids tearing down the receiver during startup race or shutdown drain).

---

## Classes

### `RelayManager`
- **Methods:**
  - `start(clientId, clientType, *args, **kwargs)` -> creates Process, creates Proxy, registers in `clients`, then starts the process.
  - `_handleMessage(message)` -> TRACE for Handshake; if `clientId` not in `clients`, warning + drop; else `proxy.receive`.
  - `_resourceCleanup` / `_stopProcesses` -> call `clearProxyHandlers(clientId)`.
