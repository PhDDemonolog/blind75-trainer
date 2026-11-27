"""
#25 · Invert Binary Tree · Easy
https://leetcode.com/problems/invert-binary-tree/

Дан корень бинарного дерева. Отразите дерево зеркально (у каждого узла поменяйте
левого и правого ребёнка местами) и верните корень.

    root = [4, 2, 7, 1, 3, 6, 9]  ->  [4, 7, 2, 9, 6, 3, 1]
    root = [2, 1, 3]              ->  [2, 3, 1]

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from typing import Optional
from lib import TreeNode


def invert_tree(root: Optional[TreeNode]) -> Optional[TreeNode]:
    pass
