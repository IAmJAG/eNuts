# ==================================================================================
from __future__ import annotations

# ==================================================================================
from uuid import UUID

# ==================================================================================
from jAGFx.IPC.message import Message
from jAGFx.serializer import jsonDecode
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot

from .__slotCreated import SlotCreated


# ==================================================================================
class SlotUpdated(SlotCreated): ...