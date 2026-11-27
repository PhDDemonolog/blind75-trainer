"""
#11 · Container With Most Water · Medium
https://leetcode.com/problems/container-with-most-water/

Дан массив height: height[i] — высота вертикальной линии в точке i.
Выберите две линии, которые вместе с осью X образуют контейнер с наибольшим
объёмом воды, и верните этот объём: min(height[i], height[j]) * (j - i).

    height = [1, 8, 6, 2, 5, 4, 8, 3, 7]  ->  49
    height = [1, 1]                       ->  1

Ожидается O(n).
"""
from typing import List


def max_area(height: List[int]) -> int:
    pass
