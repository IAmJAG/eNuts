# Implementation Details — SCRCPY emitter / bridge

## Architecture

```text
Main: ScrcpyProxyBridge  ⇄  Endpoint  ⇄  queues  ⇄  Endpoint  ⇄  ScrcpyRealBridge + emitter
```

In-process path used by eNuts DeviceManager:

```text
DeviceManager.ensureRunning
  → SCRCPYEmitter.initialize
      deployServer (using caller SCRCPYConfig unchanged)
      → video socket
      → [tunnel_forward] read 1B dummy on video
      → [if control] control socket
      → _updateMetadata (64B name + codec + size, timed)
      → createCodecContext → ON_INITIALIZED
  → emitter.start → work → ON_FRAME
```

## Module mapping

| Source | Docs |
|--------|------|
| `__SCRCPYEmitter.py` | `scrcpyEmitter.md` |
| `__footprint.py` | `footprint.md` |
| `__payloads.py` / `__messages.py` | `messages.md` |
| `__bridge.py` | `bridge.md` |

## Metadata header

- Each header field is read via `_recvExact` + `asyncio.wait_for` (`C_METADATA_TIMEOUT_S = 15.0`).
- Timeout raises `ConnectionError` that names the phase, timeout, and that the scrcpy server did not write the expected header (inspect device/encoder).
- The exception is wrapped and re-raised from `initialize.socket` after an `ON_ERROR` event so the failure is visible.
- Configuration is never mutated for diagnosis. Control, cleanup, audio, maxSize, and logLevel come from the supplied `SCRCPYConfig`. Device-side stalls are addressed on the device.

## Phase status

| Phase | Status |
|-------|--------|
| A–C | **Done** |
| D — inventory / doc close-out | **Done** |
| Metadata read timeout | **Done** |
| tunnel_forward dummy-before-control | **Done** |
| Remove diagnostic config overrides and dump helpers | **Done** (2026-12-02) |

## Notes

- Domain `send` leaves `ownerId` unset (peer default bridge).
- `Device` / `SCRCPY` expose `Properties` for Message encode/decode.
- Proxy correlation processor forwards to type handlers.
- Exceptions articulate the failure phase and message; no automatic logcat/ps dumps or config overrides remain.
