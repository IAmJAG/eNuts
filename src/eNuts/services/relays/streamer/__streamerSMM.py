# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing.shared_memory import SharedMemory

# ==================================================================================
from jAGFx.IPC.buffer import SharedMemoryManager
from jAGFx.IPC.relay import setProxyHandler
from jAGFx.types import eSharedMemoryState
from jAGFx.types.interface.communication.buffer import (
    iSharedMemoryManager,
    iSharedMemorySlot,
)
from jAGFx.types.interface.communication.messages import iMessage

# ==================================================================================
from .messages import StreamPacketInfo


# ==================================================================================
class streamerSharedMemoryManager(SharedMemoryManager):
    def __init__(
        self, slots: int, capacity: int, growthFactor: float,  maxGrowCount: int,
        maxMemoryUtilization: float, namePrefix: str, dispatch: callable
    ) -> None:
        super().__init__(slots, capacity, growthFactor, maxGrowCount, maxMemoryUtilization, namePrefix)                
        self.dispatch = dispatch

    def dispatch(self, message: iMessage): ...

    async def _syncSlotState(self, slot: iSharedMemorySlot):
        slot.state = eSharedMemoryState.WRITING        

    async def _onPayloadUpdate(self, slot: iSharedMemorySlot, length: int, payload: bytes):
        
        await super()._onPayloadUpdate(slot, length, payload)
        dictSlot: dict = slot.encode()
        info: StreamPacketInfo = StreamPacketInfo(memInfo=dictSlot)
        await self.dispatch(info)
        
