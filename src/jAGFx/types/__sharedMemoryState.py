# ==================================================================================
from __future__ import annotations

# ==================================================================================
from enum import Enum, auto


# ==================================================================================
class eSharedMemoryState(Enum):
    ERROR = auto()
    IDLE = auto()
    READY = auto() 
    WRITING = auto()
    READING = auto()
