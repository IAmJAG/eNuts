# ==================================================================================================
from importlib import import_module


# ==================================================================================================
class launchModule:
    def program(*args): ...

# ==================================================================================================
def resolveClass(typePath: str) -> type:    
    path = (typePath or "").strip()
    if path == "": raise ValueError("Type path required!")

    if "." not in path:
        raise ValueError(
            f"page type must be a full namespace (module.Class), got {path!r}"
        )

    modulePath, _, className = path.rpartition(".")
    module = import_module(modulePath)
    cls = getattr(module, className, None)

    if cls is None:
        raise AttributeError(f"module {modulePath!r} has no attribute {className!r}.")

    if not isinstance(cls, type):
        raise TypeError(f"page type {path!r} is not a class.")

    return cls