"""
#43 · Clone Graph · Medium
https://leetcode.com/problems/clone-graph/

Дана ссылка на вершину связного неориентированного графа (класс Node: val и
список neighbors). Верните глубокую копию графа — новые объекты Node с теми же
значениями и связями. Вершины пронумерованы 1..n, передаётся вершина 1.

    adj = [[2, 4], [1, 3], [2, 4], [1, 3]]  ->  копия того же графа
    adj = [[]]  ->  одна вершина без соседей;   adj = []  ->  None

(adj[i] — список соседей вершины i + 1.)
"""
from typing import Optional
from lib import Node


def clone_graph(node: Optional[Node]) -> Optional[Node]:
    pass
