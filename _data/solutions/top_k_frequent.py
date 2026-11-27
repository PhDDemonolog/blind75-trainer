# O(n) время (bucket sort по частоте), O(n) память
from collections import Counter
from typing import List


def top_k_frequent(nums: List[int], k: int) -> List[int]:
    buckets = [[] for _ in range(len(nums) + 1)]
    for x, c in Counter(nums).items():
        buckets[c].append(x)
    res = []
    for c in range(len(buckets) - 1, 0, -1):
        for x in buckets[c]:
            res.append(x)
            if len(res) == k:
                return res
    return res
