# Proxy — Implementation

## Creation guard (MUST)

Enforced by metaclass `_ProxyMeta.__call__` so every instantiation of `Proxy` or any subclass is intercepted before `__init__` runs.

```python
class _ProxyMeta(type):
    def __call__(cls, *args, **kwargs):
        if not Proxy._isCalledFromAllowedFactory():
            raise RuntimeError(
                "Proxy and all subclasses MUST be created inside ProcessHost.start."
            )
        return super().__call__(*args, **kwargs)

class Proxy(..., metaclass=_ProxyMeta):
    def __init__(self, clientId: str, process: Process, outQueue: Queue | None = None):
        super().__init__()
        # ... remainder unchanged; no guard here ...
```

`_isCalledFromAllowedFactory` walks two frames back (through the metaclass) and checks:

```python
functionName == "start" and isinstance(me, iProcessHost)
```

This matches the call site in `ProcessHost.start`:

```python
proxy: iProxy = proxyType(clientId=clientId, process=process)
```

## Why metaclass

A check only in `__init__` can be skipped by a subclass that does not call `super().__init__`. The metaclass makes the constraint impossible to bypass.

## Heartbeat expiry race resistance

`beat()` records the absolute deadline in `self._expiry` (monotonic_ns) *before* cancelling the previous task or scheduling the new one.

Parent margin is 1.0 s. Handshake ACK calls `beat(5.0)` to give a longer initial grace; subsequent Heartbeats use the reported window (normally 2.0).

The done-callback `_expire` ignores the callback when:

- the task was cancelled, or
- the task is no longer the current `_expiryTask`, or
- `monotonic_ns() < self._expiry` (a newer beat — including the Handshake ACK — has already extended the deadline).

## Recovery from DORMANT

`push` always enqueues `Heartbeat` and `Terminated`, even when the proxy is not `ACTIVE`.  
The `clientState` setter injects `ENDSIGNAL` only on `TERMINATED`. A `DORMANT` transition leaves the message processor running so the next Heartbeat can be processed, call `beat()`, and return the proxy to `ACTIVE`.

A done-callback on the processor task restarts it if the task exits while the state is still `ACTIVE`.

## Unchanged

`processMessage` behavior.


## Logical clientId

`Proxy.identity` is `str` — the same key used in `ProcessHost.proxies` and `message.ownerId`. Do not use `process.ident` as the proxy map key. Resolve the OS process only via `proxy.process`.

## Outbound queue

`ProcessHost.start` passes the per-proxy outbound `Queue` as `outQueue`. Explicit parent→child delivery uses `Proxy.send(message)`, which puts on `_outQueue`. `push` remains parent-local only so messages that arrived from the child (via `_handleMessage`) are not echoed back.
