# ==================================================================================
# src/fluxCore/actions/androidAction/injectKey/__injectKey.py
# ==================================================================================
from struct import pack

# ==================================================================================
from ....types.interface.sockets import iControlSocket
from ..__androidAction import AndroidAction as Action
from ..enums import (
    eCommandType,
    eKeyCode,
    eKeyState,
    eMetaState,
)


# ==================================================================================
class InjectKey(Action):
    def __init__(self, keyCode: eKeyCode, releaseDelay: float = 0, *args, **kwargs):
        super().__init__(None, eCommandType.INJECT_KEYCODE, *args, **kwargs)
        self.name = f"{self.name}_{keyCode.name}".upper()
        self._pkgPress: bytes = pack(">BIII", eKeyState.DOWN.value, keyCode.value, 0, eMetaState.NONE.value)
        self._pkgRelease: bytes = pack(">BIII", eKeyState.UP.value, keyCode.value, 0, eMetaState.NONE.value)
        self._releaseDelay: float = releaseDelay
        
        # Store fields for serialization
        self._keyCode = keyCode
        self._releaseDelay = releaseDelay
        self.Properties.extend(["_keyCode", "_releaseDelay"])

    async def execute(self, control: iControlSocket):
        await self.delayBefore()
        await super().execute(control, self._pkgPress)
        await self.wait(self._releaseDelay)
        await super().execute(control, self._pkgRelease)
        await self.delayAfter()
        