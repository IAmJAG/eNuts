# Implementation — deviceManager client

## Flow

```text
ProcessHost.start(..., clientId="deviceManager", worker=deviceDiscovery, ...)
  → child args include clientId
  → deviceDiscovery(..., clientId="deviceManager")
  → watcher(..., clientId="deviceManager")
  → CLIENT_ID = "deviceManager"
  → Handshake.ownerId = "deviceManager" (via own)
  → parent _clients["deviceManager"] hit
```

## Files

| Source | Role |
|--------|------|
| `__deviceDiscovery.py` | Worker + message handler |
| `__deviceManager.py` | Parent Client subclass |
