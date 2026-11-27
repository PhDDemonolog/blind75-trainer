"""
#29 · Lowest Common Ancestor of a Binary Search Tree · Medium
https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/

Дано бинарное дерево поиска (BST) и два его узла p и q. Верните их наименьшего
общего предка — самый глубокий узел, у которого оба p и q в поддереве
(узел считается потомком самого себя).

    root = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], p = 2, q = 8  ->  6
    root = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], p = 2, q = 4  ->  2

p и q передаются как узлы дерева (TreeNode), вернуть тоже нужно узел.

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from lib import TreeNode


def lowest_common_ancestor(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
    pass
