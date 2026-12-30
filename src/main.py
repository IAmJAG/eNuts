# ==================================================================================================
from importlib import import_module
from logging import DEBUG, ERROR, INFO, WARNING, getLogger
from os import environ
from sys import argv, exit

# ==================================================================================================
import __monkeyPatch

# ==================================================================================================
from jAGFx.logging import TRACE, VERBOSE, suppressedLogger
from utilities import THIRD_PARTY_LOG_LEVEL, THIRD_PARTY_LOGGERS
from utilities.module import launchModule

# ==================================================================================================
LOG_LEVEL = TRACE
# ==================================================================================================

# ==================================================================================================
def _program(module: str, app: str, clean: bool = False, *args, **kwargs):
    try:
        moduleNS: str = f"{module}.{app}"
        # Share the log file name with child processes (processEntry)
        environ["ENUTS_LOG_NAME"] = moduleNS
        addFileHandler(moduleNS, LOG_LEVEL)

        lModule: launchModule = import_module(moduleNS)
        lArguments: list[str] = RebuildArguments(argv[0], *args, **kwargs)        
        lExitCode = lModule.program(lArguments)
        return lExitCode

    except Exception as ex:  # noqa: TRY203
        raise

    finally:
        if clean:
            lFolders, lFiles = PyCacheClean()
            debug(f"Deleted {lFolders} folders and {lFiles} files")

# ==================================================================================================
def program(args: list = argv):
    setupLogging("", LOG_LEVEL)
    suppressedLogger(THIRD_PARTY_LOGGERS, THIRD_PARTY_LOG_LEVEL)
    args, kwargs = ProcessArguments(args)
    return _program(*args, **kwargs)

# ==================================================================================================
if __name__ == "__main__":
    result = program(argv)
    exit(result)
