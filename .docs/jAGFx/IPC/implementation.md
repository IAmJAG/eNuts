## Implementation

### Proxy registration order (`start`)
1. `_createProcess` (Process object not started)
2. `clientType.createProxy(...)`
3. `self.clients[clientId] = proxy`
4. `process.start()`

This closes the window where the child could put Handshake/Heartbeat on the shared queue before the parent had a routable proxy.

### `_handleMessage` soft-fail
If `message.ownerId` is absent from `self.clients`, emit a warning and return. Raising previously caused an unhandled exception in the receiver task and forced a hard stop (`ProxyNotFoundException: ('tensorProcess', 'Proxy not found: Heartbeat')`).
