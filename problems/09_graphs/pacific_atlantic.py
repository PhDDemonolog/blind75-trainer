"""
#44 · Pacific Atlantic Water Flow · Medium
https://leetcode.com/problems/pacific-atlantic-water-flow/

Дана матрица высот heights (m x n). Тихий океан касается верхнего и левого краёв,
Атлантический — нижнего и правого. Вода течёт из клетки в соседнюю (4 направления),
если высота соседа не больше текущей. Верните координаты [r, c] всех клеток, из
которых вода может попасть в оба океана (порядок не важен).

    heights = [[1, 2, 2, 3, 5],
               [3, 2, 3, 4, 4],
               [2, 4, 5, 3, 1],
               [6, 7, 1, 4, 5],
               [5, 1, 1, 2, 4]]
    ->  [[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]]
"""
from typing import List


def pacific_atlantic(heights: List[List[int]]) -> List[List[int]]:
    pass
