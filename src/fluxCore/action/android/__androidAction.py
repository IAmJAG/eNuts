# ==================================================================================
# src/fluxCore/action/android/__androidAction.py
# ==================================================================================
from struct import pack

# ==================================================================================
from ...types.interface.sockets import iControlSocket
from .. import Action
from .enums import eCommandType


# ==================================================================================
class AndroidAction(Action):
    def __init__(
        self,
        name: str = None,
        commandType: eCommandType = eCommandType.UNKNOWN,
        *args,
        **kwargs,
    ):
        name = name if name else f"ANDROID_ACTION_{commandType.name.upper()}"
        super().__init__(name, *args, **kwargs)
        self._commandType: int = commandType.value
        self.Properties.append("_commandType")

    async def execute(self, control: iControlSocket, payload: bytes):
        """Serialize command type + payload and await socket transmission.

        Socket errors propagate to the caller. Packet format is preserved:
        1-byte command type prefix followed by the action payload.
        """
        payload: bytes = pack(">B", self._commandType) + payload
        await control.send(payload)
