# O(n) время, O(n) память
from typing import Optional
from lib import TreeNode


class Codec:
    def serialize(self, root: Optional[TreeNode]) -> str:
        out = []

        def go(node):
            if not node:
                out.append("#")
                return
            out.append(str(node.val))
            go(node.left)
            go(node.right)

        go(root)
        return ",".join(out)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        tokens = iter(data.split(","))

        def go():
            tok = next(tokens)
            if tok == "#":
                return None
            node = TreeNode(int(tok))
            node.left = go()
            node.right = go()
            return node

        return go()
