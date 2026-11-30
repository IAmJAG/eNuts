## Overview & Design Context
Out-of-process streamer client under `ProcessHost`.

**Locations:**
- Worker: `src/eNuts/services/clients/streamer/__streamManager.py`
- Client: `src/eNuts/services/clients/streamer/__streamer.py`

* **Design Decision:** Logical `clientId` (e.g. device serial `"emulator-5564"`) is the ProcessHost map key. `streamStarter` sets `STREAMER_ID` and passes `clientId` into `watcher`.

---

## Classes

### `Streamer`
- **Constructor:** `Streamer(clientId: str, process: Process)` — ProcessHost-only construction.

## Functions

### `streamStarter(shutdownEvent, inQueue, outQueue, messageHandler, clientId=None)`
- Sets `STREAMER_ID = clientId`, then `await watcher(..., clientId=clientId)`.

### `streamerMessageHandler(msg, shutdownEvent, outQueue)`
- On Handshake: starts beat task.

## Sample Usage

```python
processHost.start(
    worker=streamStarter,
    clientType=Streamer,
    clientId="emulator-5564",
    handler=streamerMessageHandler,
)
```
