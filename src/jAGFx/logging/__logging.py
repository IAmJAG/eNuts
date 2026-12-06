# ==================================================================================
from logging import (
    CRITICAL,
    DEBUG,
    ERROR,
    FATAL,
    INFO,
    WARNING,
    addLevelName,
)
from sys import exc_info
from sys import exit as _exit

# ==================================================================================
from .__log import log

# ==================================================================================
TRACE: int = 15
VERBOSE: int = 1
addLevelName(TRACE, "TRACE")
addLevelName(VERBOSE, "VERBOSE")
EXITONERROR: bool = True
# ==================================================================================

# ==================================================================================
def _resolveErr(err: Exception | None) -> Exception | None:
    """Use explicit err, else the active exception from an enclosing except block."""
    if err is not None:
        return err
    lActive = exc_info()[1]
    if isinstance(lActive, BaseException):
        return lActive
    return None

# ==================================================================================
def trace(
    message: str | tuple | list | dict,
    err: Exception = None,
    color: str = "green",
    *args,
    **kwargs,
):
    """Log at TRACE level.

    color: optional console color name (colorlog style, e.g. "green", "cyan", "yellow").
           Default is "green". Ignored by file handlers.
    """
    log(messages=message, level=TRACE, err=err, color=color, *args, **kwargs)

# ==================================================================================
def verbose(message: str | tuple | list | dict, err: Exception = None, color: str = "cyan", *args, **kwargs):
    log(messages=message, level=VERBOSE, err=err, color=color, *args, **kwargs)

# ==================================================================================
def debug(message: str | tuple | list | dict, err: Exception = None, *args, **kwargs):
    log(messages=message, level=DEBUG, err=err, *args, **kwargs)

# ==================================================================================
def info(message: str | tuple | list | dict, err: Exception = None, *args, **kwargs):
    log(messages=message, level=INFO, err=err, *args, **kwargs)

# ==================================================================================
def warning(message: str | tuple | list | dict, err: Exception = None, *args, **kwargs):
    log(messages=message, level=WARNING, err=err, *args, **kwargs)

# ==================================================================================
def error(message: str | tuple | list | dict, err: Exception = None, *args, **kwargs):
    lErr = _resolveErr(err)
    log(messages=message, level=ERROR, err=lErr)
    if err is not None:
        _exitOnError(err)

# ==================================================================================
def critical(message: str | tuple | list | dict, err: Exception = None, *args, **kwargs):
    lErr = _resolveErr(err)
    log(messages=message, level=CRITICAL, err=lErr)
    if err is not None:
        _exitOnError(err)

# ==================================================================================
def fatal(message: str | tuple | list | dict, err: Exception = None, *args, **kwargs):
    lErr = _resolveErr(err)
    log(messages=message, level=FATAL, err=lErr, *args, **kwargs)
    if err is not None:
        _exitOnError(err)

# ==================================================================================
def _exitOnError(err: Exception):
    if EXITONERROR:
        lExitCode: int = -1
        if hasattr(err, "errno"):
            lExitCode = err.errno

        _exit(lExitCode)
