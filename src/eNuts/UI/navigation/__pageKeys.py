# ==================================================================================
from __future__ import annotations

# ==================================================================================
PAGE_DASHBOARD = "dashboard"
PAGE_DEVICES = "devices"
PAGE_TOOLS = "tools"
PAGE_TRAINING = "training"
PAGE_DS_BUILDER = "dsBuilder"
PAGE_KG_RECORDER = "kg-recorder"
PAGE_SETTINGS = "settings"

G_DEVICE_KEY_PREFIX = "device:"
G_DEVICE_NONE = "device:none"


# ==================================================================================
def devicePageKeyFromId(deviceId: str) -> str:
    """Stable pageKey from device id/serial."""
    cleaned = (deviceId or "").strip()
    if not cleaned: return G_DEVICE_NONE
    return f"{G_DEVICE_KEY_PREFIX}{cleaned}"


# ==================================================================================
def devicePageKey(nameOrId: str) -> str:
    cleaned = (nameOrId or "").strip()
    if not cleaned or cleaned == "(no devices)":
        return G_DEVICE_NONE
    return f"{G_DEVICE_KEY_PREFIX}{cleaned}"


# ==================================================================================
def serialFromPageKey(key: str) -> str | None:
    """Extract serial from device:<serial> page key."""
    if not key or not key.startswith(G_DEVICE_KEY_PREFIX): return None
    serial = key[len(G_DEVICE_KEY_PREFIX) :].strip()
    if not serial or serial == "none":
        return None
    return serial
