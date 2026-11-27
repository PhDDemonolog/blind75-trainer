"""
#45 · Course Schedule · Medium
https://leetcode.com/problems/course-schedule/

Есть num_courses курсов (0..n-1). prerequisites[i] = [a, b] означает, что перед
курсом a нужно пройти курс b. Верните True, если можно пройти все курсы.

    num_courses = 2, prerequisites = [[1, 0]]          ->  True
    num_courses = 2, prerequisites = [[1, 0], [0, 1]]  ->  False

Ожидается O(V + E).
"""
from typing import List


def can_finish(num_courses: int, prerequisites: List[List[int]]) -> bool:
    pass
