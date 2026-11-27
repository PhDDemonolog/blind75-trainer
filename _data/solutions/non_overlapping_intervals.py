# O(n log n) время, O(1) доп. память
from typing import List


def erase_overlap_intervals(intervals: List[List[int]]) -> int:
    removed = 0
    end = float("-inf")
    for s, e in sorted(intervals, key=lambda x: x[1]):
        if s >= end:
            end = e
        else:
            removed += 1
    return removed
