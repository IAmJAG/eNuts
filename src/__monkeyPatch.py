# ==================================================================================================
import builtins

# ==================================================================================================
from asyncio import sleep as asyncSleep
from time import sleep

# ==================================================================================================
from jAGFx.logging import (
    addFileHandler,
    critical,
    debug,
    error,
    fatal,
    info,
    managedCall,
    removeFileHandler,
    setNamespaceLevel,
    setupLogging,
    stopLogging,
    trace,
    verbose,
    warning,
)

# ==================================================================================================
from jAGFx.types import Color, Is, isAny, isListOfT, isNone, isNoOpMethod, isUnion
from utilities import (
    ProcessArguments,
    PyCacheClean,
    RebuildArguments,
    StripAnsi,
    createTask,
    getEventLoop,
    getRunningLoop,
    logTaskException,
)

# ==================================================================================================
# types
# ==================================================================================================
setattr(builtins, "Color", Color)

# ==================================================================================================
# GLOBAL default value
# ==================================================================================================
setattr(builtins, "EMPTY", "")
setattr(builtins, "EMPTYLIST", [])
setattr(builtins, "EMPTYDICT", {})
setattr(builtins, "EMPTYSET", set())
setattr(builtins, "TAB", "\t")
setattr(builtins, "LF", "\n")

# ==================================================================================================
# GLOBAL functions - directory/cache management
# ==================================================================================================
setattr(builtins, "PyCacheClean", PyCacheClean)

# ==================================================================================================
# GLOBAL functions - argument management
# ==================================================================================================
setattr(builtins, "ProcessArguments", ProcessArguments)
setattr(builtins, "RebuildArguments", RebuildArguments)

# ==================================================================================================
# GLOBAL functions - time extensions
# ==================================================================================================
setattr(builtins, "wait", sleep)
setattr(builtins, "asyncWait", asyncSleep)

# ==================================================================================================
# GLOBAL functions - type check
# ==================================================================================================
setattr(builtins, "isUnion", isUnion)
setattr(builtins, "isAny", isAny)
setattr(builtins, "isNone", isNone)
setattr(builtins, "isListOfT", isListOfT)
setattr(builtins, "Is", Is)
setattr(builtins, "isNoOpMethod", isNoOpMethod)

# ==================================================================================================
# GLOBAL functions - logging
# ==================================================================================================
setattr(builtins, "setNamespaceLevel", setNamespaceLevel)
setattr(builtins, "setupLogging", setupLogging)
setattr(builtins, "addFileHandler", addFileHandler)
setattr(builtins, "stopLogging", stopLogging)
setattr(builtins, "removeFileHandler", removeFileHandler)

# ==================================================================================================
setattr(builtins, "verbose", verbose)
setattr(builtins, "trace", trace)
setattr(builtins, "debug", debug)
setattr(builtins, "error", error)
setattr(builtins, "info", info)
setattr(builtins, "warning", warning)
setattr(builtins, "critical", critical)
setattr(builtins, "fatal", fatal)
setattr(builtins, "managedCall", managedCall)

# ==================================================================================================
# GLOBAL functions - string
# ==================================================================================================
setattr(builtins, "StripAnsi", StripAnsi)

# ==================================================================================================
# GLOBAL functions - asyncio
# ==================================================================================================
setattr(builtins, "createTask", createTask)
setattr(builtins, "getEventLoop", getEventLoop)
setattr(builtins, "getRunningLoop", getRunningLoop)
setattr(builtins, "logTaskException", logTaskException)
