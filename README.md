# eNuts IPC lifecycle fix

Copy the files in this archive into the matching paths in your local eNuts repository, replacing the existing files.

## Changed files

- `src/jAGFx/IPC/relay/__proxy.py`
  - Removes queue draining when a proxy becomes ACTIVE. The ACK is written to the client queue immediately before activation; draining queues during that transition can discard the ACK before the child process reads it.
  - Corrects the `isinstance` check and delegates to `Relay.receive` without passing `self` twice.
- `src/jAGFx/IPC/relay/__client.py`
  - Starts the heartbeat coroutine as a background task and returns from handshake handling immediately, allowing the relay receive loop to continue processing messages.
  - Avoids starting a second heartbeat task if one is already running.
- `src/jAGFx/services/__subscription.py`
  - Uses the callback and arguments passed into `_asyncRunner`, rather than the outer loop variables. This ensures asynchronous subscriptions invoke the intended callback with its own arguments.

## Apply

1. Back up the three existing files.
2. Extract this archive at the root of your local eNuts repository, preserving the folder structure and allowing overwrite.
3. Run the IPC lifecycle/startup scenario repeatedly, including multiple clients if applicable.

This archive changes only the three files listed above. It does not modify the GitHub branch.
