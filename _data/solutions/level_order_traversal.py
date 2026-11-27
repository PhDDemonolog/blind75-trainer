# O(n) время, O(n) память
from collections import deque
from typing import List, Optional
from lib import TreeNode


def level_order(root: Optional[TreeNode]) -> List[List[int]]:
    if not root:
        return []
    res, q = [], deque([root])
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        res.append(level)
    return res
