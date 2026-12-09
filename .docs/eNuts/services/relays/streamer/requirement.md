## Requirement

Observe whether `_initialize` is scheduled more than once and correlate each schedule to a Handshake `messageId` and payload, without suppressing the double schedule.

## Acceptance

- TRACE lines appear for each `_handshake` entry and each `_initialize` entry.
- `msgId` on handshake schedule lines can be matched to Proxy ACK / Client.startup dispatch lines.
- Control flow and scheduling semantics are unchanged from pre-instrumentation behavior.
