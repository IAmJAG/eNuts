# ==================================================================================
from logging import log as LOG
from threading import RLock
from types import FrameType
from typing import Dict, List, Set, Tuple

# ==================================================================================
from utilities import StripAnsi, formatTrace, getCallersFrame, getFrameInfo

# ==================================================================================
from ..types import isListOfT
from .data import BaseSourceInformation, CallerInformation

# ==================================================================================
LF = "\n"
TAB = "\t"
LOGLOCK: RLock = RLock()


# ==================================================================================
def _log(messages: List[str] | str, level: int, extra: Dict):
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
            raise ex


# ==================================================================================
def log(
    messages: str | List[str] | Tuple[str] | Dict[str, str] | Set[str],
    level: int,
    err: Exception = None,
    frame: FrameType = None,
    color: str | None = None,
    *args,
    **kwargs,
) -> None:
    if frame is None: frame = getCallersFrame()

    if frame is None:
        raise ValueError("Could not determine caller's frame.")

    frameInfo = getFrameInfo(frame)
    callerInfo: BaseSourceInformation = CallerInformation(**frameInfo)    

    lExtra: Dict[str, str] = dict[str, str](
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

    if isinstance(messages, Tuple):
        messages = list(messages)

    if isinstance(messages, Dict):
        messages = [f"{key}: {value}" for key, value in messages.items()]

    if isinstance(messages, Set):
        messages = list(messages)

    if err is not None:
        traceLine = formatTrace(err)
        if traceLine: messages.extend(traceLine)

    _log(messages, level, lExtra)
