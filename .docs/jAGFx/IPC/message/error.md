## Overview & Design Context

Terminal IPC message that carries a **picklable** failure report from child to parent.

* **Problem (20261209 logs):** `Error` used to wrap a live `CompoundException(message, inner)`. Multiprocessing `Queue.get` unpickle called `CompoundException.__init__` without `inner` → `TypeError: CompoundException.__init__() missing 1 required positional argument: 'inner'`.
* **Design Decision:** Payload is `ErrorPayload` only (strings, dicts, lists). Live exceptions are converted at construction time via `errorPayloadFromException`. No `BaseException` crosses the process boundary.
* **Logging:** `ErrorPayload.getTrace()` matches `utilities.__frame.formatTrace` so `error(..., err=payload)` prints process/thread origin and a readable `file:lineno in name` path.

---

## Classes

### `ErrorPayload` (`Serializable`)
- **Purpose:** Picklable error body for IPC.
- **Fields:** `message`, `typeName`, `tracePath` (list of `file:lineno in name`), `origin` (Process / ThreadId / ThreadName), `sources` (structured frames for `getTrace`).
- **Methods:**
  - `getTrace() -> dict` — contract used by `formatTrace`.
  - `__str__` — message plus indented trace path lines.

### `errorPayloadFromException(message=None, inner=None) -> ErrorPayload`
- **Purpose:** Child-side factory. Captures type, text, origin, and traceback; discards the live exception.

### `Error` (`Message`)
- **Purpose:** Terminal message (`isTerminal=True`) whose payload is always `ErrorPayload`.
- **Methods:**
  - `__init__(correlationId=None, messageId=None, message=None, inner=None, payload=None)` — if `payload` is omitted, builds one from `message` / `inner`.

---

## Call pattern

```python
# Child (e.g. Streamer worker)
await self.dispatch(Error(message="Worker failed", inner=ex))

# Parent handler (e.g. StreamerProxy)
async def _error(self, message: Error) -> bool:
    error(f"[{self.clientId}] remote Error", err=message.payload)
    self.raiseEvent("ERROR", self.clientId, message.payload)
    return True
```
