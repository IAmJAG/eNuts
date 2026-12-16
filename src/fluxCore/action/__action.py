# ==================================================================================
# src/fluxCore/actions/__action.py
# ==================================================================================
from asyncio import sleep as asyncSleep
from typing import Any

# ==================================================================================
from jAGFx.serializer import Serializable
from ..types.interface.action import iActionMetadata

# ==================================================================================
DEVICE_MINIMUM_WAIT: float = 0.01
# ==================================================================================

# ==================================================================================
class Action(iActionMetadata, Serializable):
    def __init__(self, name: str, data = {}, dbe: float = 0.0, dae: float = 0.0):
        # Call Serializable.__init__ directly: super().__init__() skips it due to
        # MRO with iActionMetadata Protocol (Protocol bases don't chain __init__).
        Serializable.__init__(self)
        self._name: str = name
        self._data: dict = data
        self._delayBefore: float = dbe
        self._delayAfter: float = dae

        self.Properties.extend(["name", "data", "_delayBefore", "_delayAfter"])

    @property
    def name(self) -> str: 
        return self._name

    @name.setter
    def name(self, value: str):
        self._name = value
    
    @property
    def data(self) -> dict: 
        return self._data

    async def wait(self, time: float = None):
        if time is None or time == 0: time = DEVICE_MINIMUM_WAIT
        await asyncSleep(time)

    async def delayBefore(self, time: float = None): 
        if time is None:
            time = DEVICE_MINIMUM_WAIT
        await asyncSleep(time)

    async def delayAfter(self, time: float = None): 
        if time is None:
            time = DEVICE_MINIMUM_WAIT
        await asyncSleep(time)

    async def execute(self) -> Any:
        raise NotImplementedError("Execute method must be implemented by subclasses of Action")
