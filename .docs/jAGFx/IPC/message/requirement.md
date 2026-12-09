# IPC message — Error / ErrorPayload requirements

## Functional

- **FR-1:** `Error` is a terminal `Message` (`isTerminal=True`).
- **FR-2:** `Error.payload` is always an `ErrorPayload` (or constructed as one); never a live `BaseException` / `CompoundException`.
- **FR-3:** Child may call `Error(message=..., inner=ex)`; construction must convert `inner` into a picklable `ErrorPayload` before `Queue.put`.
- **FR-4:** `ErrorPayload` must support `getTrace()` with keys `Message`, `Origin`, `Sources` so `formatTrace` works without special cases.
- **FR-5:** `Terminate(error=...)` must accept `None`, `ErrorPayload`, or `BaseException` and only place `ErrorPayload | None` on the wire.
- **FR-6:** Parent handlers must not `raise message.payload` as if it were an `Exception`; they log via `error(..., err=payload)` and/or raise domain events.

## Non-functional

- **NFR-1:** Round-trip through `multiprocessing.Queue` (pickle) must not raise on `Error` / `Terminate` with a captured failure.
- **NFR-2:** Trace path is human-readable (`file:lineno in name`) for log inspection without a debugger on the child process.
