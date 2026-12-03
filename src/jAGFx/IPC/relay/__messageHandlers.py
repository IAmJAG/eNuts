# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import current_process
from typing import Awaitable, Callable

# ==================================================================================
from ...types.interface.communication.messages import iMessage
from ..message import Handshake


# ==================================================================================
async def _handshake(message: iMessage):
    assert isinstance(message, Handshake), f"Invalid message type, expecting [HandShake], got [{type(message).__name__}]"
    debug(f"[{current_process().ident}] ACKNOWLEGED")
    return False

# ==================================================================================
MESSAGE_HANDLER_MAP: list[type[iMessage], Callable[[iMessage], Awaitable]] = dict[
    type[iMessage], Callable[[iMessage], Awaitable]
]()

MESSAGE_HANDLER_MAP[Handshake] = _handshake
# ==================================================================================


