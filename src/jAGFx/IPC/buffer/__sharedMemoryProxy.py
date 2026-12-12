# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from multiprocessing.shared_memory import SharedMemory
from typing import Callable

# ==================================================================================
from psutil import virtual_memory
from psutil._ntuples import svmem

# ==================================================================================
from ...IPC.relay import getProxyHandler, setProxyHandler
from ...types import eSharedMemoryState
from ...types.interface.communication.buffer import (
    iSharedMemoryProxy,
    iSharedMemorySlot,
)
from ...types.interface.communication.messages import iMessage

# ==================================================================================
from ...workflow import workflow, workflowMethod
from ..__exceptions import UnhandledMessageException
from .__sharedMemoryManager import SharedMemoryManager
from .__sharedMemorySlot import SharedMemorySlot
from .messages import DestroySlot, SlotCreated, SlotStateChanged, SlotUpdated

# ==================================================================================
MAXIMUM_GROWTH_FACTOR: float = 0.3  # 30%
MINIMUM_GROWTH_FACTOR: float = 0.1  # 10%
MAXIMUM_GROWTH_CAP: int = 30
MINIMUM_GROWTH_CAP: int = 10

MAXIMUM_MEMORY_UTILIZATION_CAP: float = 0.9 # 90%
MINIMUM_MEMORY_UTILIZATION_CAP: float = 0.6 # 60%
# ==================================================================================

# ==================================================================================
@workflow
class iSharedMemoryProxy(iSharedMemoryProxy, SharedMemoryManager): 
    def __init__(
            self, clientId: str, slots: int, capacity: int,
            dispatcher: Callable[[iMessage], None]
        ) -> None:
        super().__init__(clientId, slots, capacity, dispatcher)
        self._clientId: str = clientId
        setProxyHandler(clientId, SlotUpdated, self._slotUpdated)
        setProxyHandler(clientId, DestroySlot, self._destroySlot)
        setProxyHandler(clientId, SlotStateChanged, self._slotStateChanged)

    #region [MESSAGE HANDLERS]
    async def _slotUpdated(self, message: SlotUpdated):
        try:
            slot: iSharedMemorySlot = SharedMemorySlot()            
            slot.decode(message.payload)
            return True
        
        except Exception:
            raise 

    async def _slotStateChanged(self, message: SlotStateChanged):
        try:            
            name: str = message.name
            if name not in self.slots:
                raise RuntimeError(f"Slot {name} could not be found from the proxy")

            self.slots[name] = message.state
            return True        
        
        except Exception:
            raise

    async def _destroySlot(self, message: DestroySlot):
        self.destroy(message.name)
        return True
    #endregion

    async def receive(self, message: iMessage) -> bool:
        msgType = type(message)
        try: 
            handler = getProxyHandler(self.clientId, msgType)

        except Exception as ex:
            warning("Unhandled exception", ex)

        finally:            
            handled: bool = False if handler is None else await handler(message)
            if not handled: 
                warning("Unhandled message", UnhandledMessageException(message))
        
        return handled

    def destroy(self, name: str):
        segment: SharedMemory = self._segments.get(name, None)
        if segment is None: return
        segment.close()

    @workflowMethod
    def _initializeSlots(self):
        capacity: int = self._capacity
        slots: int = self._tempSlots
        for index in range(slots):
            name: str = self._generateSlotName(index)
            self._createSlot(name=name, capacity=capacity)

        super()._initializeSlots()
    