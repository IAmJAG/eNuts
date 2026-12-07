# ==================================================================================================
def findNextBitFlag(bitMask: int) -> int:
    """Return the lowest available (unset) bit as a power-of-two flag."""
    mask: int = abs(bitMask)
    next: int = ~mask & (mask + 1)
    return next

# ==================================================================================================
def findNextBitIndex(bitMask: int) -> int:
    """Return the zero-based index of the lowest available (unset) bit."""
    nextFlag = findNextBitFlag(bitMask)
    bitIndex = nextFlag.bit_length() - 1
    return bitIndex

# ==================================================================================================
def removeBitFlag(bitMask: int, bitFlag: int) -> int:
    """Remove bitFlag from bitMask and return the updated mask."""
    mask = abs(bitMask)
    flag = abs(bitFlag)
    updatedMask = mask & ~flag
    return updatedMask