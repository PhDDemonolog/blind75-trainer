"""
#31 · Validate Binary Search Tree · Medium
https://leetcode.com/problems/validate-binary-search-tree/

Дан корень бинарного дерева. Верните True, если это корректное дерево поиска:
все значения в левом поддереве строго меньше узла, в правом — строго больше,
и оба поддерева тоже BST.

    root = [2, 1, 3]                       ->  True
    root = [5, 1, 4, None, None, 3, 6]     ->  False
    root = [5, 4, 6, None, None, 3, 7]     ->  False  (3 < 5, но в правом поддереве)

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from typing import Optional
from lib import TreeNode


def is_valid_bst(root: Optional[TreeNode]) -> bool:
    pass
