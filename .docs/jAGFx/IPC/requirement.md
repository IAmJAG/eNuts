## Requirements

- Child process messages must be routable as soon as the process is started.
- A single orphaned message (unknown clientId) must not abort the shared receiver loop.
- Proxy-side message handlers must be cleared when a proxy is stopped or cleaned up.
