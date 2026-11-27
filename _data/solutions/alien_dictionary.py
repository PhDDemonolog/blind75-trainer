# O(C) время, C — суммарная длина слов; O(1) память (алфавит фиксирован)
from collections import deque
from typing import List


def alien_order(words: List[str]) -> str:
    graph = {c: set() for w in words for c in w}
    indeg = {c: 0 for c in graph}
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y:
                if y not in graph[x]:
                    graph[x].add(y)
                    indeg[y] += 1
                break
        else:
            if len(a) > len(b):
                return ""
    q = deque(c for c in graph if indeg[c] == 0)
    order = []
    while q:
        c = q.popleft()
        order.append(c)
        for d in graph[c]:
            indeg[d] -= 1
            if indeg[d] == 0:
                q.append(d)
    return "".join(order) if len(order) == len(graph) else ""
