from lib import *
import copy, inspect


def run(t, m):
    def lca(vals, p, q):
        root = build_tree(vals)
        r = m.lowest_common_ancestor(root, find_node(root, p), find_node(root, q))
        return getattr(r, "val", r)

    T1 = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5]
    for vals, p, q, exp in [(T1, 2, 8, 6), (T1, 2, 4, 2), (T1, 3, 5, 4), (T1, 0, 5, 2), (T1, 7, 9, 8), ([2, 1], 2, 1, 2), ([2, 1, 3], 3, 1, 2)]:
        t.eq(lambda v=vals, p=p, q=q: lca(v, p, q), exp, f"root = {vals}, p = {p}, q = {q} (сравнивается .val ответа)")
