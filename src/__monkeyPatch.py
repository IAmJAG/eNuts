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
from jAGFx.types import Color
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
from utilities.types.typeCheck import (
    Is,
    isAny,
    isListOfT,
    isNone,
    isNoOpMethod,
    isUnion,
)

# ==================================================================================================
# types
# ==================================================================================================
builtins.Color = Color

# ==================================================================================================
# GLOBAL default value
# ==================================================================================================
builtins.EMPTY = ""
builtins.EMPTYLIST = []
builtins.EMPTYDICT = {}
builtins.EMPTYSET = set()
builtins.TAB = "\t"
builtins.LF = "\n"

# ==================================================================================================
# GLOBAL functions - directory/cache management
# ==================================================================================================
builtins.PyCacheClean = PyCacheClean

# ==================================================================================================
# GLOBAL functions - argument management
# ==================================================================================================
builtins.ProcessArguments = ProcessArguments
builtins.RebuildArguments = RebuildArguments

# ==================================================================================================
# GLOBAL functions - time extensions
# ==================================================================================================
builtins.wait = sleep
builtins.asyncWait = asyncSleep

# ==================================================================================================
# GLOBAL functions - type check
# ==================================================================================================
builtins.isUnion = isUnion
builtins.isAny = isAny
builtins.isNone = isNone
builtins.isListOfT = isListOfT
builtins.Is = Is
builtins.isNoOpMethod = isNoOpMethod

# ==================================================================================================
# GLOBAL functions - logging
# ==================================================================================================
builtins.setNamespaceLevel = setNamespaceLevel
builtins.setupLogging = setupLogging
builtins.addFileHandler = addFileHandler
builtins.stopLogging = stopLogging
builtins.removeFileHandler = removeFileHandler

# ==================================================================================================
builtins.verbose = verbose
builtins.trace = trace
builtins.debug = debug
builtins.error = error
builtins.info = info
builtins.warning = warning
builtins.critical = critical
builtins.fatal = fatal
builtins.managedCall = managedCall

# ==================================================================================================
# GLOBAL functions - string
# ==================================================================================================
builtins.StripAnsi = StripAnsi

# ==================================================================================================
# GLOBAL functions - asyncio
# ==================================================================================================
builtins.createTask = createTask
builtins.getEventLoop = getEventLoop
builtins.getRunningLoop = getRunningLoop
builtins.logTaskException = logTaskException
