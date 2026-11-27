"""
#33 · Construct Binary Tree from Preorder and Inorder Traversal · Medium
https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/

Даны массивы preorder и inorder — прямой и симметричный обходы бинарного дерева
с различными значениями. Восстановите дерево и верните его корень.

    preorder = [3, 9, 20, 15, 7], inorder = [9, 3, 15, 20, 7]  ->  [3, 9, 20, None, None, 15, 7]
    preorder = [-1], inorder = [-1]                           ->  [-1]

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from typing import List, Optional
from lib import TreeNode


def build_tree_pre_in(preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
    pass
