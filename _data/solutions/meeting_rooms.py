# O(n log n) время, O(1) доп. память
from typing import List


def can_attend_meetings(intervals: List[List[int]]) -> bool:
    intervals = sorted(intervals)
    return all(intervals[i][0] >= intervals[i - 1][1] for i in range(1, len(intervals)))
