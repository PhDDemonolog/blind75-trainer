# O(N^(T/M)) время в худшем случае (T — target, M — минимальный кандидат)
from typing import List


def combination_sum(candidates: List[int], target: int) -> List[List[int]]:
    candidates = sorted(candidates)
    res, path = [], []

    def bt(start, remaining):
        if remaining == 0:
            res.append(path[:])
            return
        for i in range(start, len(candidates)):
            c = candidates[i]
            if c > remaining:
                break
            path.append(c)
            bt(i, remaining - c)
            path.pop()

    bt(0, target)
    return res
