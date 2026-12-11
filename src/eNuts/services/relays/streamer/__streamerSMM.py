# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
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
from .messages import RequestToWrite, SlotUpdate, StreamPacketInfo


# ==================================================================================
class streamerSharedMemoryManager(SharedMemoryManager):
    def __init__(
        self, slots: int, capacity: int, growthFactor: float,  maxGrowCount: int,
        maxMemoryUtilization: float, namePrefix: str, dispatch: callable
    ) -> None:
        super().__init__(slots, capacity, growthFactor, maxGrowCount, maxMemoryUtilization, namePrefix)                
        self.dispatch = dispatch

        self._pendingEcho: dict[type[iMessage], dict[str, dict]] = dict[type[iMessage], dict[str, dict]]()

    def dispatch(self, message: iMessage): ...

    async def _requestToWriteEcho(self, message: RequestToWrite):
        name: str = str(message.payload)
        rwtPendings: dict[str, dict] = self._pendingEcho.pop(RequestToWrite, None)

        if rwtPendings is None:
            raise RuntimeError("Request To Write pending group not found")

        payload = rwtPendings.get(name, None)
        if payload is None:
            raise RuntimeError("Request To Write pending payload not found.")
        
        super()._onPayloadUpdate(name, payload)
        
        

    async def _slotUpdate(self, slot: iSharedMemorySlot):
        slotUpdate: SlotUpdate = SlotUpdate()
        await self.dispatch(slotUpdate)

    async def _slotUpdateEcho(self, message: SlotUpdate):

        
        slot: iSharedMemorySlot = self.slots[message.payload.name]
        name: str = slot.name
        
                # memory: SharedMemory = self._memorySlots.get(name, None)
                # if memory is None: raise IndexError(f"{name} not found! info and slot not sync.")
        
                # capacity: int = self._capacity
                # newCap = max(length, capacity)
        
                # if newCap > capacity:
                #     capacity = newCap
                #     # Release and re-allocate
                #     self.release(name)
                #     memory = self.allocate(name, capacity)
        
                # memory.buf[:length] = payload
                # self._slots[name] = slot.update(capacity)
                # self._memorySlots[name] = memory
                # self._capacity = capacity        

    async def _onPayloadUpdate(self, name: str, payload: bytes):
        self._pendingEcho[RequestToWrite][name] = payload                
        rtw: RequestToWrite = RequestToWrite(name=name)        
        self.dispatch(rtw)
        
