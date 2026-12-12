# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import current_process
from typing import Awaitable, Callable

# ==================================================================================
from ...types.interface.communication.messages import iMessage
from ..message import Handshake, Heartbeat


# ==================================================================================
async def _handshake(message: iMessage):
    assert isinstance(message, Handshake), f"Invalid message type, expecting [HandShake], got [{type(message).__name__}]"
    debug(f"[{current_process().ident}] ACKNOWLEGED")
    return True

async def _heartbeat(message: iMessage):
    assert isinstance(message, Heartbeat), (f"Invalid message type, expecting [Heartbeat], got [{type(message).__name__}]")
    debug(f"[{current_process().ident}] HEARTBEAT")
    return True

# ==================================================================================
# Client-side (child process): one map per process. Unchanged semantics.
MESSAGE_HANDLER_MAP: dict[type[iMessage], Callable[[iMessage], Awaitable]] = dict[
    type[iMessage], Callable[[iMessage], Awaitable]
]()

MESSAGE_HANDLER_MAP[Handshake] = _handshake
MESSAGE_HANDLER_MAP[Heartbeat] = _heartbeat

# ==================================================================================
# Proxy-side (main process): handlers compartmentalized by clientId.
# Lookup always requires clientId so proxies cannot overwrite each other.
PROXY_HANDLER_MAP: dict[str, dict[type[iMessage], Callable[[iMessage], Awaitable]]] = {}

# ==================================================================================
def setProxyHandler(
    clientId: str, messageType: type[iMessage], handler: Callable[[iMessage], Awaitable],
) -> None:
    if clientId not in PROXY_HANDLER_MAP: PROXY_HANDLER_MAP[clientId] = {}
    PROXY_HANDLER_MAP[clientId][messageType] = handler

# ==================================================================================
def getProxyHandler(clientId: str, messageType: type[iMessage]) -> Callable[[iMessage], Awaitable]:
    try:
        return PROXY_HANDLER_MAP[clientId][messageType]

    except KeyError as ex:
        warning("Unhandled message", ex)

# ==================================================================================
def clearProxyHandlers(clientId: str) -> None:
    PROXY_HANDLER_MAP.pop(clientId, None)


# ==================================================================================
