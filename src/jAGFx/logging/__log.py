# ==================================================================================
from logging import log as LOG
from threading import RLock
from types import FrameType
from typing import Optional

# ==================================================================================
from utilities import StripAnsi, formatTrace, getCallersFrame, getFrameInfo
from utilities.types.typeCheck import isListOfT

# ==================================================================================
from .data import BaseSourceInformation, CallerInformation

# ==================================================================================
LF = "\n"
TAB = "\t"
LOGLOCK: RLock = RLock()


# ==================================================================================
def _log(messages: list[str] | str, level: int, extra: dict):
    if not isListOfT(messages, str) and not isinstance(messages, str):
        raise TypeError(
            f"Expected an string or list of strings got {type(messages).__name__}."
        )

    with LOGLOCK:
        try:
            messages = (
                StripAnsi(messages)
                if isinstance(messages, str)
                else [StripAnsi(message) for message in messages]
            )
            LOG(level, LF.join(messages), extra=extra)

        except Exception as ex:
            raise 


# ==================================================================================
def log(
    messages: str | list[str] | tuple[str] | dict[str, str] | set[str],
    level: int, err: Optional[Exception] = None, frame: Optional[FrameType] = None,
    color: str | None = None
) -> None:
    if frame is None: frame = getCallersFrame()

    if frame is None:
        raise ValueError("Could not determine caller's frame.")

    frameInfo = getFrameInfo(frame)
    callerInfo: BaseSourceInformation = CallerInformation(**frameInfo)    

    lExtra: dict[str, str] = dict[str, str](
        {
            "caller": callerInfo,
            "sns": callerInfo.sns,
            "domain": callerInfo.module if not callerInfo.klass else callerInfo.klass,
            "member": callerInfo.member,
            "file": callerInfo.file,
            "package": callerInfo.package,            
        }        
    )

    # Optional per-call color (used by trace; ignored by file formatter)
    if color is not None:
        lExtra["traceColor"] = color

    if isinstance(messages, str):
        messages = [messages]

    if isinstance(messages, tuple):
        messages = list(messages)

    if isinstance(messages, dict):
        messages = [f"{key}: {value}" for key, value in messages.items()]

    if isinstance(messages, set):
        messages = list(messages)

    if err is not None:
        traceLine = formatTrace(err)
        if traceLine: messages.extend(traceLine)

    _log(messages, level, lExtra)
