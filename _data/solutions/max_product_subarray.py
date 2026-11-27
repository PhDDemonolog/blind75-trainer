# O(n) время, O(1) память
from typing import List


def max_product(nums: List[int]) -> int:
    best = hi = lo = nums[0]
    for x in nums[1:]:
        cands = (x, x * hi, x * lo)
        hi, lo = max(cands), min(cands)
        best = max(best, hi)
    return best
