"""
#32 · Kth Smallest Element in a BST · Medium
https://leetcode.com/problems/kth-smallest-element-in-a-bst/

Дан корень BST и число k. Верните k-е по возрастанию значение (k с единицы).

    root = [3, 1, 4, None, 2], k = 1                 ->  1
    root = [5, 3, 6, 2, 4, None, None, 1], k = 3     ->  3

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from typing import Optional
from lib import TreeNode


def kth_smallest(root: Optional[TreeNode], k: int) -> int:
    pass
