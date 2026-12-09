## Implementation

### TRACE sites (`__streamer.py`)

1. `_initialize` ENTER: `clientId`, `id(self)`, asyncio task name.
2. `_handshake` ENTER: `clientId`, `id(self)`, `message.messageId`, `payload`, task name.
3. `_handshake` after `createTask(self._initialize)`: `initTask` name and `msgId`.
4. `_deviceStreamInitialized` ENTER: `payload`, `msgId`.

### Correlation procedure

1. Collect all `_handshake ENTER` lines → count and `msgId` set.
2. Collect all `_handshake scheduled _initialize` lines → map `msgId` → `initTask`.
3. Collect all `_initialize ENTER` lines → match task names / count.
4. Cross-reference Proxy/Client/Relay Handshake TRACE lines by the same `msgId`.
