# ==================================================================================================
from asyncio import CancelledError, set_event_loop
from asyncio import Event as asyncEvent
from ctypes import windll
from sys import platform

# ==================================================================================================
from qasync import QEventLoop

# ==================================================================================================
from jAGFx.dependencyInjection import Provider
from jAGFx.types.interface.configuration import iConfiguration

# ==================================================================================================
from ..application import eNutsApplication
from ..configuration import eNutsConfiguration
from ..types.interface.configuration import iENUTSConfiguration
from ..UI.windows import ENUTSWindow


# ==================================================================================================
async def main(app: eNutsApplication, *args, **kwargs):
    shutdownEvent: asyncEvent = asyncEvent()
    win: ENUTSWindow | None = None

    try:
        # Dependency Injection
        Provider.RegisterSingleton(iConfiguration, eNutsConfiguration)

        cfg: iENUTSConfiguration = Provider.Resolve(iConfiguration)
        if platform == "win32":
            windll.shell32.SetCurrentProcessExplicitAppUserModelID(cfg.applicationId)

        await app.asyncSetStyeSheet(cfg.theme)

        verbose("creating ENUTSWindow")
        win = ENUTSWindow(shutdownEvent, cfg)
        verbose("ENUTSWindow created; showing")
        win.show()

        await shutdownEvent.wait()
        if win is not None:
            await win.WaitForShutdown()

    except CancelledError:
        verbose("Shutdown initiated.")

    except Exception as ex:
        error("Error occur", ex)

    finally:
        try:            

            if not shutdownEvent.is_set():
                shutdownEvent.set()

        except CancelledError:
            verbose("RelayManager shutdown was cancelled.")

        except Exception as ex:
            error("RelayManager shutdown failed", ex)

        finally:
            app.quit()


# ==================================================================================================
def program(*args):
    app: eNutsApplication = eNutsApplication()
    app.setQuitOnLastWindowClosed(False)
    
    loop: QEventLoop = QEventLoop(app)

    set_event_loop(loop)
    args, kwargs = ProcessArguments(args)

    with loop:
        loop.run_until_complete(main(app, *args, **kwargs))


# ==================================================================================================
if __name__ == "__main__":
    program()
