# O(n) время, O(1) память
from typing import List


def _line(nums):
    prev, cur = 0, 0
    for x in nums:
        prev, cur = cur, max(cur, prev + x)
    return cur


def rob(nums: List[int]) -> int:
    if len(nums) == 1:
        return nums[0]
    return max(_line(nums[1:]), _line(nums[:-1]))
