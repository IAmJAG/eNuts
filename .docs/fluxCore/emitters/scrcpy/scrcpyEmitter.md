## Overview & Design Context

`SCRCPYEmitter` streams Android video/control via scrcpy. It combines `AsyncService` and `SCRCPY`.

* **Design:** Event payloads never pass the emitter instance. Metadata uses a base `SCRCPY` from `toSCRCPY`. Errors raise `RuntimeError` via `ON_ERROR` (and re-raise) with phase and message that articulate the failure (deploy, socket/metadata timeout, codec). All emitter-raised events use `asyncRaiseEvent` or `raiseEvent`.
* **Configuration:** Caller-supplied `SCRCPYConfig` (or defaults) is honored. `control`, `cleanup`, `audio`, `maxSize`, `logLevel`, and other fields are not overridden.
* **Metadata header:** After video (and optional control) sockets connect, `_updateMetadata` reads the optional 1B dummy (when `tunnelForward`), then 64B device name + 4B codec + 4B width + 4B height from the **video** socket. Each field is guarded by `wait_for` (`C_METADATA_TIMEOUT_S`, default 15s). A hang or timeout raises `ConnectionError` (with phase, timeout, and note that the server did not write the header) through `initialize.socket` so the caller fails visibly instead of blocking forever. Device-side issues (encoder, Android version, AVD) are diagnosed on the device, not by mutating emitter config.

---

## Classes

### `SCRCPYEmitter`

- **Purpose:** Async scrcpy session — deploy server, open sockets, emit frames and metadata.
- **Methods:**
  - `toSCRCPY(emitter)` (classmethod) → base `SCRCPY` with copied `id`/`name`/`codecId`/`width`/`height`.
  - `initialize(GPUID, GPUReady)` → deploy using the given config, open sockets, timed metadata, codec; may `ON_ERROR` then re-raise.
  - `_updateMetadata(sckt, timeout)` → timed header read; emits `metadata begin` then `metadata id=…` on success.
  - `work` → frame loop until stopped (`frame id=… n=…` traces for n≤3 and every 30th).
  - `ControlSocket` (property) → control channel or `None`.
  - Inherited: `start` / `stop` / `pause` / `resume` (`AsyncService`).

---

## Events

| Event | Payload |
|-------|---------|
| `ON_STARTING` / `ON_STARTED` / `ON_STOPPING` / `ON_STOPPED` | — |
| `ON_PAUSED` / `ON_RESUMED` | — |
| `ON_METADATA_UPDATE` | base `SCRCPY` |
| `ON_FRAME` | `iFrame` |
| `ON_ERROR` | `RuntimeError` (phase + message) |
| `ON_INITIALIZED` | codec context (local) |

---

## Sample Usage

```python
from fluxCore.emitters import SCRCPYEmitter
from fluxCore.devices import SCRCPY

emitter = SCRCPYEmitter(serial="...")

async def onMeta(scrcpy: SCRCPY) -> None:
    assert type(scrcpy) is SCRCPY
    print(scrcpy.width, scrcpy.height, scrcpy.codecId)

async def onError(err: RuntimeError) -> None:
    print(err)

emitter.subscribe("ON_METADATA_UPDATE", onMeta)
emitter.subscribe("ON_ERROR", onError)
```
