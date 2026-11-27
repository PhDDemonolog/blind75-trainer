# O(n) время, O(h) память
from typing import Optional
from lib import TreeNode


def is_valid_bst(root: Optional[TreeNode]) -> bool:
    def ok(node, lo, hi):
        if not node:
            return True
        if not (lo < node.val < hi):
            return False
        return ok(node.left, lo, node.val) and ok(node.right, node.val, hi)

    return ok(root, float("-inf"), float("inf"))
