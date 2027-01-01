import math
from decimal import ROUND_HALF_UP, Decimal


def minimumFloorDivisble(values, n):
    if n == 0: raise ValueError("n must be non-zero")

    minVal = abs(min(values, default=None))
    if minVal is None: return None

    return (minVal // n) * n

