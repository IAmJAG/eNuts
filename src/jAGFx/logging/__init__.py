# ==================================================================================
from .__logging import (
    TRACE,
    VERBOSE,
    critical,
    debug,
    error,
    fatal,
    info,
    trace,
    verbose,
    warning,
)
from .__utilities import (
    addFileHandler,
    managedCall,
    removeFileHandler,
    setNamespaceLevel,
    setupLogging,
    stopLogging,
    suppressedLogger,
    unsuppressedLogger,
)

# ==================================================================================
LF = "\n"
TAB = "\t"

# ==================================================================================
__all__ = [
    "removeFileHandler",
    "setNamespaceLevel",
    "setupLogging",
    "addFileHandler",
    "stopLogging",
    "managedCall",
    "VERBOSE",
    "verbose",
    "TRACE",
    "trace",
    "debug",
    "info",
    "warning",
    "error",
    "critical",
    "fatal",
    "suppressedLogger",
    "unsuppressedLogger",
]
