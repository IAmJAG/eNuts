## Requirements

- `tensorProcess` remains in `self.clients` for its entire process lifetime.
- `getStreamer` must obtain the tensor proxy without unregistering it.
- Starting a Streamer must not break Heartbeat routing for the tensor (or any other) proxy.

## Acceptance

- After `getStreamer` starts a Streamer, `CLIENT_TENSOR_SERVER in self.clients` is still true when the tensor was already running.
- No `ProxyNotFoundException` for `('tensorProcess', 'Proxy not found: Heartbeat')` caused by registry removal in `getStreamer`.
