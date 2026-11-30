## Overview & Design Context
Out-of-process device discovery client and parent-side `DeviceManager` proxy under `ProcessHost`.

**Locations:**
- Worker: `src/eNuts/services/clients/deviceManager/__deviceDiscovery.py`
- Client: `src/eNuts/services/clients/deviceManager/__deviceManager.py`

* **Design Decision:** Logical `clientId` (typically `"deviceManager"`) is the ProcessHost map key and message `ownerId`. `deviceDiscovery` accepts `clientId` and passes it to `watcher`.

---

## Classes

### `DeviceManager`
- **Purpose:** Parent-side `Client` subclass holding the discovered device map.
- **Constructor:** `DeviceManager(clientId: str, process: Process)` — must be created only via `ProcessHost.start`.

## Functions

### `deviceDiscovery(shutdownEvent, inQueue, outQueue, messageHandler, clientId=None)`
- **Behavior:** Forwards to `watcher(..., clientId=clientId)` so Handshake/Heartbeat carry the logical name.

### `deviceMessageHandler(msg, shutdownEvent, outQueue)`
- On Handshake: starts discovery + beat tasks.

## Sample Usage

```python
processHost.start(
    worker=deviceDiscovery,
    clientType=DeviceManager,
    clientId="deviceManager",
    handler=deviceMessageHandler,
)
```
