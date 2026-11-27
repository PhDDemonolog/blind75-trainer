"""
#28 · Subtree of Another Tree · Easy
https://leetcode.com/problems/subtree-of-another-tree/

Даны корни деревьев root и sub_root. Верните True, если в root есть узел, поддерево
которого (узел и все его потомки) полностью совпадает с sub_root.

    root = [3, 4, 5, 1, 2], sub_root = [4, 1, 2]  ->  True
    root = [3, 4, 5, 1, 2, None, None, None, None, 0], sub_root = [4, 1, 2]  ->  False

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from typing import Optional
from lib import TreeNode


def is_subtree(root: Optional[TreeNode], sub_root: Optional[TreeNode]) -> bool:
    pass
