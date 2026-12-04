# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from ..types.interface.communication.messages import iMessage


# ====================================================================================================
class ProxyNotFoundException(Exception):
    def __init__(self, clientId: str| int, *args):        
        super().__init__(clientId, *args)
        self._clientId:  str | int = clientId

    @property
    def clientId(self) ->str | int:
        return self._clientId

class UnhandledMessageException(Exception):
    def __init__(self, message: iMessage,*args):
        msg: str = f"Unhandled message: {type(message).__name__}"
        super().__init__(msg, *args)

        self._payload = message.payload

    @property
    def payload(self):
        return self._payload

# ====================================================================================================
__all__ = ["ProxyNotFoundException", "UnhandledMessageException"]