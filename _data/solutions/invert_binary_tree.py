# O(n) время, O(h) память
from typing import Optional
from lib import TreeNode


def invert_tree(root: Optional[TreeNode]) -> Optional[TreeNode]:
    if root:
        root.left, root.right = invert_tree(root.right), invert_tree(root.left)
    return root
