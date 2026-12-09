## Implementation

`RelayManager._handleMessage` checks `type(message).__name__ == "Handshake"` and emits TRACE before client lookup / `proxy.receive`.
