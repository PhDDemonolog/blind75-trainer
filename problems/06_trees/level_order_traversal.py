"""
#30 · Binary Tree Level Order Traversal · Medium
https://leetcode.com/problems/binary-tree-level-order-traversal/

Дан корень бинарного дерева. Верните значения узлов по уровням:
слева направо, уровень за уровнем.

    root = [3, 9, 20, None, None, 15, 7]  ->  [[3], [9, 20], [15, 7]]
    root = []                             ->  []

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from typing import List, Optional
from lib import TreeNode


def level_order(root: Optional[TreeNode]) -> List[List[int]]:
    pass
