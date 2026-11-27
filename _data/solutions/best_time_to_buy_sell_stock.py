# O(n) время, O(1) память
from typing import List


def max_profit(prices: List[int]) -> int:
    lo = float("inf")
    best = 0
    for p in prices:
        lo = min(lo, p)
        best = max(best, p - lo)
    return best
