## Implementation

### Files

- `__client.py`: processEntry construction TRACE; startup Handshake dispatch TRACE; Client._handshake ENTER TRACE.
- `__proxy.py`: Proxy._handshake ENTER and ACK dispatch TRACE (`msgId`, payload before/after).
- `__relay.py`: Relay.receive / Relay.dispatch Handshake TRACE; workflow `_` ENTER/EXIT TRACE.

### How to read the double-take

Same `msgId` appearing on two `_handshake scheduled _initialize` lines means two handler entries for one logical message identity (or reused message object). Distinct `msgId` values mean two distinct Handshake messages.
