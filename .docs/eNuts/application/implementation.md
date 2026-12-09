## Implementation

### `getStreamer` tensor lookup
```python
tensorServer = self.clients.get(CLIENT_TENSOR_SERVER)
if tensorServer is None:
    tensorServer = self.start(CLIENT_TENSOR_SERVER, TensorServerClient)
```
Must not `pop`: the tensor child keeps dispatching Heartbeats on the shared queue; the proxy must remain in `self.clients` for `_handleMessage` routing.
