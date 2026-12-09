## Requirement

Log whether `getStreamer` starts a new Streamer or returns an existing client, to separate UI/service double-call from in-process double `_initialize`.

## Acceptance

- TRACE shows `alreadyInClients` and the clients map keys on each `getStreamer` call.
- TRACE marks the `start(Streamer)` path only when a new process is spawned.
