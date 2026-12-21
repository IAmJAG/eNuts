# eNutsServices — unified kw slice

## What it is
`eNutsServices` extends `RelayManager`, owning device discovery, the shared tensor process, and per-device streamers.

## What it does
- `deviceManager` — starts `DeviceDiscovery` once if missing (`CLIENT_DEVICE_MANAGER = "deviceManager"`); returns proxy from `clients`.
- `getStreamer(clientId, cfg)` — get-or-starts `tensorServer` (`CLIENT_TENSOR_SERVER = "tensorProcess"`) via `self.clients.get` (never `pop`); starts `Streamer` for `clientId` if absent; returns proxy.
- `CLIENT_DEVICE_MANAGER` / `CLIENT_TENSOR_SERVER` module constants.

## How to use it
Access via `shell.services`; call `deviceManager` or `getStreamer(clientId, cfg)`.

## Verification
- **Status:** verified (.src/ and .docs/ align)
- **Code anchor:** file:src/eNuts/application/__ENUTSServices.py#L25 (class eNutsServices), line 31 (deviceManager), line 38 (getStreamer)
- **Doc anchor:** slice:.docs/eNuts/application/ENUTSServices.md#L1 (overview: extends RelayManager), line 12 (deviceManager/getStreamer)

## Contracts / Invariants
- `deviceManager` created at most once per service lifetime.
- `getStreamer` never pops `tensorProcess` from the client registry (avoids `ProxyNotFoundException` on subsequent Heartbeats).
