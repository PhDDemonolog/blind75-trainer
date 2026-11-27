"""
#27 · Same Tree · Easy
https://leetcode.com/problems/same-tree/

Даны корни двух бинарных деревьев p и q. Верните True, если деревья одинаковы:
совпадает структура и значения во всех узлах.

    p = [1, 2, 3], q = [1, 2, 3]     ->  True
    p = [1, 2],    q = [1, None, 2]  ->  False

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from typing import Optional
from lib import TreeNode


def is_same_tree(p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
    pass
