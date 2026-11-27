# O(n) время, O(1) память
from typing import List


def missing_number(nums: List[int]) -> int:
    res = len(nums)
    for i, x in enumerate(nums):
        res ^= i ^ x
    return res
