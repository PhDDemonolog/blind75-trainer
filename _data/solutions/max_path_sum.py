# O(n) время, O(h) память
from typing import Optional
from lib import TreeNode


def max_path_sum(root: Optional[TreeNode]) -> int:
    best = float("-inf")

    def down(node):
        nonlocal best
        if not node:
            return 0
        left = max(0, down(node.left))
        right = max(0, down(node.right))
        best = max(best, node.val + left + right)
        return node.val + max(left, right)

    down(root)
    return best
