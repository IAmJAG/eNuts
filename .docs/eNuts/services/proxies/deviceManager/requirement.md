# Requirements — deviceManager client

## Functional

- **FR-1:** Started only through `ProcessHost.start` with a stable logical `clientId` (e.g. `"deviceManager"`).
- **FR-2:** Worker must forward `clientId` into `watcher` so message `ownerId` matches `ProcessHost.clients` keys.
- **FR-3:** Parent `DeviceManager.identity` is that same logical string.

## Design

Logical clientId is the single identity key; OS PID is not used for routing.
