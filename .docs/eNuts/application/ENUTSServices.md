## Overview & Design Context
`eNutsServices` extends `RelayManager` and owns device discovery, the shared tensor process, and per-device streamers.

* **Design Decision / Deviation Notes:** `getStreamer` looks up `tensorProcess` with `self.clients.get` (not `pop`). Removing the proxy from the registry while the child still runs caused `ProxyNotFoundException` on subsequent Heartbeats.

---

## Classes

### `eNutsServices`
- **Methods:**
  - `deviceManager` -> start `DeviceDiscovery` once if missing; return proxy from `clients`.
  - `getStreamer(clientId, cfg)` -> ensure `tensorProcess` is registered (get-or-start, never pop); start `Streamer` for `clientId` if absent; return proxy.
