"""
#34 · Binary Tree Maximum Path Sum · Hard
https://leetcode.com/problems/binary-tree-maximum-path-sum/

Путь в дереве — последовательность узлов, где соседние соединены ребром; каждый узел
встречается не более раза, путь не обязан проходить через корень и содержит хотя бы
один узел. Верните максимальную сумму значений по всем путям.

    root = [1, 2, 3]                          ->  6
    root = [-10, 9, 20, None, None, 15, 7]    ->  42  (15 -> 20 -> 7)
    root = [-3]                               ->  -3

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from typing import Optional
from lib import TreeNode


def max_path_sum(root: Optional[TreeNode]) -> int:
    pass
