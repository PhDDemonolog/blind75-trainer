# O(n log n) время, O(n) память
import heapq
from typing import List


def min_meeting_rooms(intervals: List[List[int]]) -> int:
    ends = []
    for start, end in sorted(intervals):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)
        else:
            heapq.heappush(ends, end)
    return len(ends)
