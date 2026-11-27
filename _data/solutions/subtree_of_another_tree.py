# O(n * m) время, O(h) память
from typing import Optional
from lib import TreeNode


def _same(p, q):
    if not p or not q:
        return p is q
    return p.val == q.val and _same(p.left, q.left) and _same(p.right, q.right)


def is_subtree(root: Optional[TreeNode], sub_root: Optional[TreeNode]) -> bool:
    if not sub_root:
        return True
    if not root:
        return False
    return _same(root, sub_root) or is_subtree(root.left, sub_root) or is_subtree(root.right, sub_root)
