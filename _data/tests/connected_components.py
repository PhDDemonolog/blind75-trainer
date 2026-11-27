from lib import *
import copy, inspect


def run(t, m):
    f = m.count_components
    t(f, (5, [[0, 1], [1, 2], [3, 4]]), 2)
    t(f, (5, [[0, 1], [1, 2], [2, 3], [3, 4]]), 1)
    t(f, (1, []), 1)
    t(f, (3, []), 3)
    t(f, (4, [[0, 1], [1, 0], [2, 3]]), 2)
    t(f, (6, [[0, 1], [1, 2], [2, 0], [3, 4]]), 3)
