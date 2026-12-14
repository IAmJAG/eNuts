# ====================================================================================================
from typing import get_args


# ====================================================================================================
def isAnInstance(typeInstance) -> bool:
    return isinstance(typeInstance, object) and not isinstance(typeInstance, type)

# ====================================================================================================
def getGenericType(typeInstance, index: int = 0) -> type:
    if not isAnInstance(typeInstance):
        raise TypeError("Unable to retrive generic type, arguments were expected to be an instance of any class.")

    genericType = getattr(typeInstance, "__orig_class__", None)
    if genericType is None:
        raise TypeError(f"{type(typeInstance).__name__} must be instantiated first.")

    typeArgs = get_args(genericType)
    if not typeArgs: raise TypeError("generic type is not defined.")
    return typeArgs[index]
