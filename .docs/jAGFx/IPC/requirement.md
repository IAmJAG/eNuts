## Requirement

Parent-process TRACE when a Handshake is routed from the shared queue to the owning proxy.

## Acceptance

- Each routed Handshake logs `ownerId`, `msgId`, and `payload`.
