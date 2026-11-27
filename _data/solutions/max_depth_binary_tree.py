# O(n) время, O(h) память
from typing import Optional
from lib import TreeNode


def max_depth(root: Optional[TreeNode]) -> int:
    if not root:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))
