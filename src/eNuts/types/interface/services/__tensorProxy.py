# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from jAGFx.types.interface.communication.relay import iProxy


# ==================================================================================
@runtime_checkable
class iTensorServerProxy(iProxy, Protocol): ...