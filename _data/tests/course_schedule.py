from lib import *
import copy, inspect


def run(t, m):
    f = m.can_finish
    t(f, (2, [[1, 0]]), True)
    t(f, (2, [[1, 0], [0, 1]]), False)
    t(f, (1, []), True)
    t(f, (3, [[0, 1], [1, 2], [2, 0]]), False)
    t(f, (5, [[1, 4], [2, 4], [3, 1], [3, 2]]), True)
    t(f, (3, [[1, 1]]), False)
    t(f, (60, [[i, i + 1] for i in range(59)] + [[i, i + 2] for i in range(58)]), True)
