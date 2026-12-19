# ==================================================================================
from enum import Enum


# ==================================================================================
class eRecorderState(Enum):
    IDLE = "Idle"
    RECORDING = "Recording"
    STOPPING = "Stopping"
    ERROR = "Error"
