# ==================================================================================
# src/fluxCore/actions/androidAction/injectKey/__injectKeyBase.py
# ==================================================================================
from struct import pack

# ==================================================================================
from ....types.interface.sockets import iControlSocket
from ..__androidAction import AndroidAction as Action
from ..enums import eCommandType, eKeyCode, eKeyState, eMetaState


# ==================================================================================
class InjectKeyBase(Action):
    def __init__(
        self,         
        keyCode: eKeyCode,
        keyState: eKeyState,
        repeat: int = 0, 
        metaState: eMetaState = eMetaState.NONE,
        *args, **kwargs,
    ):
        super().__init__(None, eCommandType.INJECT_KEYCODE, *args, **kwargs)
        self.name = f"{self.name}_{keyCode.name}_{keyState.name}".upper()
        self._pkg: bytes = pack(">BIII", keyState.value, keyCode.value, repeat, metaState.value)
        
        # Store fields for serialization
        self._keyCode = keyCode
        self._keyState = keyState
        self._repeat = repeat
        self._metaState = metaState
        self.Properties.extend(["_keyCode", "_keyState", "_repeat", "_metaState"])

    async def execute(self, control: iControlSocket):
        await self.delayBefore()
        await super().execute(control, self._pkg)
        