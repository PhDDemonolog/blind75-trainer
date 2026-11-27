# O(n) время, O(1) память
from typing import List


def rob(nums: List[int]) -> int:
    prev, cur = 0, 0
    for x in nums:
        prev, cur = cur, max(cur, prev + x)
    return cur
