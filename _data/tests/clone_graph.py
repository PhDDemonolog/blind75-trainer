from lib import *
import copy, inspect


def run(t, m):
    def cl(adj):
        orig = build_graph(adj)
        originals = set(map(id, graph_nodes(orig).values()))
        c = m.clone_graph(orig)
        if orig is None:
            return [] if c is None else f"ожидался None, получено {c!r}"
        a = graph_to_adj(c)
        if a != adj:
            return a
        shared = sorted(v for v, n in graph_nodes(c).items() if id(n) in originals)
        if shared:
            return f"вершины {shared} не скопированы — это те же объекты, что в исходном графе"
        return a

    for adj in [[[2, 4], [1, 3], [2, 4], [1, 3]], [[]], [], [[2], [1]], [[2, 3], [1, 3], [1, 2]], [[2], [1, 3], [2, 4], [3, 5], [4]]]:
        t.eq(lambda a=adj: cl(a), adj, f"adj = {adj}")
