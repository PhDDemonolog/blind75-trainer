# O(m * n) время, O(1) доп. память
from typing import List


def spiral_order(matrix: List[List[int]]) -> List[int]:
    res = []
    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            res.append(matrix[top][c])
        for r in range(top + 1, bottom + 1):
            res.append(matrix[r][right])
        if top < bottom and left < right:
            for c in range(right - 1, left - 1, -1):
                res.append(matrix[bottom][c])
            for r in range(bottom - 1, top, -1):
                res.append(matrix[r][left])
        top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
    return res
