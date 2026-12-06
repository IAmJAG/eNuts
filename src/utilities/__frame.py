# ==================================================================================================
from inspect import FrameInfo, currentframe, getframeinfo, getmodule
from os.path import abspath, basename
from traceback import FrameSummary, format_exception

# ==================================================================================================
from types import FrameType, ModuleType
from typing import Any, Dict, List, Set, Type

# ==================================================================================================
IGNORE_MODULES = (
    "builtins",
    "__builtin__",
    "importlib",
    "_frozen_importlib",
    "jAGFx.logging",
    "jAGFx.workflow",
    "utilities.__asyncio",
)
# ==================================================================================================

# ==================================================================================================
def getCallersFrame(frame: FrameType = None, otherIgnoreModules: Set = set()) -> FrameType:
    # Get the caller's frame - which is one step above the current frame
    frame = frame or currentframe().f_back 
    lThisFile = abspath(__file__)

    while frame:
        lFrameInfo: FrameInfo = getframeinfo(frame)
        lFrameFile: str = abspath(lFrameInfo.filename)

        lModule: ModuleType = getmodule(frame)
        lModuleName: str = lModule.__name__ if lModule else None

        IsThisFile = lFrameFile == lThisFile
        IsBuiltIn: bool = lModuleName.startswith(IGNORE_MODULES) or lFrameInfo.filename.startswith("<")        

        if not IsThisFile and not IsBuiltIn: 
            return frame
        
        if frame.f_back is None: 
            return frame
        
        return getCallersFrame(frame.f_back, otherIgnoreModules)

    return None

# ==================================================================================================
def FormatFrame(frame: FrameSummary, fullfilename: bool = False) -> str:
    if fullfilename:
        return f"{frame.filename} in {frame.name} at line {frame.lineno}"    
    return f"{basename(frame.filename)} in {frame.name} at line {frame.lineno}"

# ==================================================================================================
def getFrameInfo(frame: FrameType): 
    module: str = ""

    cls: Type = frame.f_locals.get("__class__", None)
    if cls is None:
        self = frame.f_locals.get("self", None)
        if self is not None:
            cls = type(self)

        else:
            cls = frame.f_locals.get("cls")

    clsName: str = cls.__name__ if cls is not None else ""
        
    if "__name__" in frame.f_globals:
        module = frame.f_globals["__name__"].split(".")[-1]

    return {
        "File": frame.f_code.co_filename or "",
        "Package": frame.f_globals["__package__"] or "",
        "Module": module,
        "Class": clsName,
        "Member": frame.f_code.co_name or "",
        "LineNo": frame.f_lineno or -1,
    }

# ==================================================================================================
def getCallableFromFrame(frame: FrameType):
    name = frame.f_code.co_name    
    if name in frame.f_locals: return frame.f_locals[name]
    if "self" in frame.f_locals:
        obj = frame.f_locals["self"]
        member = getattr(obj.__class__, name, None)
        if member is None: return member
        if isinstance(member, property): return member
        return getattr(obj, name, None)
    return frame.f_globals.get(name, None)

# ==================================================================================================
def formatTrace(err) -> List[str]:
    """
    Return stack-trace lines for any exception.

    Prefer a custom getTrace() when present; otherwise use stdlib traceback.
    Always returns a list (never None) so callers can safely extend.
    """
    try:
        if hasattr(err, "getTrace"):
            trace: Dict[str, Any] = err.getTrace()

            traceStr: List[str] = []
            traceStr.append(f"{TAB}{trace['Message']}:")
            traceStr.append(f"{TAB}Process: {trace['Origin']['Process']}")
            traceStr.append(f"{TAB}Thread: {trace['Origin']['ThreadId']} -> {trace['Origin']['ThreadName']}")
            traceStr.append(f"{LF}{TAB}Sources:")
            for origins in trace["Sources"]:
                if origins["File"].endswith("__init__.py") or origins["Package"].endswith(IGNORE_MODULES):
                    continue
                traceStr.append(f"{TAB * 2}{origins['File']}:{origins['LineNo']}")

            return traceStr

        # Standard Exception path — always emit a usable traceback        
        lines: List[str] = format_exception(type(err), err, err.__traceback__)

        # strip trailing newlines so the formatter can re-join cleanly
        return [line.rstrip("\n") for line in lines if line.strip()]

    except Exception as ex:
        raise ex
