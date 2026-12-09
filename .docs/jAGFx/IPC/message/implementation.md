# IPC message — Error / ErrorPayload implementation

## Layout

| Path | Role |
|------|------|
| `src/jAGFx/IPC/message/__error.py` | `ErrorPayload`, `errorPayloadFromException`, `Error` |
| `src/jAGFx/IPC/message/__terminate.py` | `Terminate` coerces `error` to `ErrorPayload \| None` |
| `src/jAGFx/IPC/message/__init__.py` | Exports `Error`, `ErrorPayload`, `errorPayloadFromException` |
| `src/eNuts/services/relays/streamer/__streamerProxy.py` | `_error` logs payload; does not re-raise it |

## Pickle failure that motivated the change

```text
File "...\multiprocessing\queues.py", in get
    return _ForkingPickler.loads(res)
TypeError: CompoundException.__init__() missing 1 required positional argument: 'inner'
```

`CompoundException(message, inner)` stored only `message` in `Exception.args`; unpickle could not reconstruct `inner`.

## Construction flow

```text
Error(message, inner)
        │
        ▼
errorPayloadFromException
        │  extract_tb → tracePath / sources
        │  current_process / current_thread → origin
        ▼
ErrorPayload (Serializable)
        │
        ▼
Message.payload  →  Queue.put  →  parent Queue.get  →  handler
```

## Parent handling

`StreamerProxy._error` uses `error(..., err=payload)` so `formatTrace` uses `getTrace()`, then raises subscription event `ERROR` with the same payload.
