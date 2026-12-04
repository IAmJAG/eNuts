# ==================================================================================
from __future__ import annotations

# ==================================================================================
import inspect

# ==================================================================================
from ....types.interface.communication.relay import iProxy


# ==================================================================================
class _proxyMeta(type(iProxy)):
    def __call__(cls, *args, **kwargs):
        if not cls._isCalledFromAllowedFactory():
            raise RuntimeError(
                "Proxy and all subclasses MUST be created via static method "
                "createProxy on a class that descends from iProxy."
            )
        return super().__call__(*args, **kwargs)

    @classmethod
    def _isCalledFromAllowedFactory(cls) -> bool:
        frame = inspect.currentframe()
        try:
            # Frame 0: _isCalledFromAllowedFactory
            # Frame 1: _ProxyMeta.__call__
            # Frame 2: actual caller of Proxy(...) / subclass(...)
            callerFrame = frame.f_back.f_back if frame and frame.f_back else None
            if callerFrame is None:
                return False

            # Must be the static factory named createProxy
            if callerFrame.f_code.co_name != "createProxy":
                return False

            # Staticmethod has no self; resolve the owning class.
            owner: type | None = None

            # classmethod path (cls in locals)
            clsLocal = callerFrame.f_locals.get("cls")
            if isinstance(clsLocal, type):
                owner = clsLocal

            else:
                # staticmethod / nested: co_qualname is "Class.createProxy" or "Outer.Inner.createProxy"
                qualname = callerFrame.f_code.co_qualname
                if "." in qualname:
                    classPath = qualname.rsplit(".", 1)[0]
                    parts = classPath.split(".")
                    candidate = callerFrame.f_globals.get(parts[0])
                    for part in parts[1:]:
                        if candidate is None:
                            break
                        candidate = getattr(candidate, part, None)

                    if isinstance(candidate, type):
                        owner = candidate

            if owner is None:
                return False

            # Owning class must be a descendant of iProxy
            try:
                return issubclass(owner, T)

            except TypeError:
                return False

        finally:
            del frame
