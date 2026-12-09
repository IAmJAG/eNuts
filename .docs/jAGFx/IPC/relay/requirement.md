## Requirement

Emit TRACE evidence for Handshake origin (Client.startup), Client-side handler entry, and process construction so a double `_initialize` can be correlated to Handshake traffic without guessing.

## Acceptance

- Each Handshake dispatch from `Client.startup` logs `msgId`.
- Each `Client._handshake` entry logs the same identity fields.
- `processEntry` logs instance identity after construction.
