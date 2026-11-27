"""Структуры данных в формате LeetCode и хелперы для тестов."""
from collections import deque
from typing import List, Optional

_LIMIT = 100000


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        return f"ListNode({to_list(self)})"


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return f"TreeNode({tree_to_list(self)})"


class Node:
    """Вершина неориентированного графа (Clone Graph)."""

    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []

    def __repr__(self):
        return f"Node({self.val}, neighbors={[getattr(n, 'val', n) for n in self.neighbors]})"


def _bad(kind, x):
    r = repr(x)
    if len(r) > 80:
        r = r[:77] + "..."
    return f"<не {kind}: {r}>"


# ---------- связные списки ----------

def build_list(vals, pos=-1):
    """[1, 2, 3] -> 1 -> 2 -> 3. pos >= 0 замыкает хвост на узел с этим индексом."""
    nodes = [ListNode(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes[0] if nodes else None


def to_list(head):
    if head is None:
        return []
    if not (hasattr(head, "val") and hasattr(head, "next")):
        return _bad("ListNode", head)
    out = []
    while head is not None:
        if not (hasattr(head, "val") and hasattr(head, "next")):
            return _bad("ListNode", head)
        out.append(head.val)
        if len(out) > _LIMIT:
            return "<цикл в списке>"
        head = head.next
    return out


# ---------- деревья ----------

def build_tree(vals):
    """Level-order с None, как на LeetCode: [3, 9, 20, None, None, 15, 7]."""
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def tree_to_list(root):
    if root is None:
        return []
    out = []
    q = deque([root])
    seen = 0
    while q:
        node = q.popleft()
        if node is None:
            out.append(None)
            continue
        if not (hasattr(node, "val") and hasattr(node, "left") and hasattr(node, "right")):
            return _bad("TreeNode", node)
        seen += 1
        if seen > _LIMIT:
            return "<цикл в дереве>"
        out.append(node.val)
        q.append(node.left)
        q.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def find_node(root, val):
    """Первый (в порядке обхода) узел дерева с данным значением."""
    stack = [root]
    while stack:
        node = stack.pop()
        if node is None:
            continue
        if node.val == val:
            return node
        stack.append(node.right)
        stack.append(node.left)
    return None


# ---------- графы ----------

def build_graph(adj):
    """adj[i] — соседи вершины i+1 (вершины нумеруются с 1). Возвращает вершину 1 или None."""
    if not adj:
        return None
    nodes = [Node(i + 1) for i in range(len(adj))]
    for i, nbrs in enumerate(adj):
        nodes[i].neighbors = [nodes[j - 1] for j in nbrs]
    return nodes[0]


def graph_nodes(node):
    """{val: node} для всех вершин, достижимых из node."""
    if node is None:
        return {}
    seen = {}
    stack = [node]
    while stack:
        cur = stack.pop()
        if cur.val in seen:
            continue
        seen[cur.val] = cur
        stack.extend(cur.neighbors)
    return seen


def graph_to_adj(node):
    if node is None:
        return []
    if not (hasattr(node, "val") and hasattr(node, "neighbors")):
        return _bad("Node", node)
    seen = {}
    stack = [node]
    while stack:
        cur = stack.pop()
        if not (hasattr(cur, "val") and hasattr(cur, "neighbors")):
            return _bad("Node", cur)
        if cur.val in seen:
            continue
        seen[cur.val] = cur
        if len(seen) > _LIMIT:
            return "<слишком большой граф>"
        stack.extend(cur.neighbors)
    n = max(seen)
    return [sorted(getattr(x, "val", x) for x in seen[i].neighbors) if i in seen else []
            for i in range(1, n + 1)]


# ---------- design-задачи ----------

def run_ops(cls, names, args):
    """Последовательность вызовов в стиле LeetCode: ["Trie", "insert", ...], [[], ["a"], ...].
    Первый элемент — конструктор (в ответе None)."""
    obj = cls(*args[0])
    out = [None]
    for name, a in zip(names[1:], args[1:]):
        out.append(getattr(obj, name)(*a))
    return out


# ---------- нормализаторы ----------

def srt2(x):
    """Порядок не важен ни снаружи, ни внутри: [[2,1],[3]] ~ [[3],[1,2]]."""
    return sorted(sorted(i) for i in x)


def rows(x):
    """Порядок строк не важен, порядок внутри строки важен (координаты, интервалы)."""
    return sorted(list(i) for i in x)


def as_lists(x):
    """Кортежи -> списки, порядок сохраняется."""
    return [list(i) for i in x]
