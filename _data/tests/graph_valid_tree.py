from lib import *
import copy, inspect


def run(t, m):
    f = m.valid_tree
    t(f, (5, [[0, 1], [0, 2], [0, 3], [1, 4]]), True)
    t(f, (5, [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]]), False)
    t(f, (1, []), True)
    t(f, (2, []), False)
    t(f, (4, [[0, 1], [1, 2], [2, 0]]), False)
    t(f, (3, [[0, 1], [1, 2]]), True)
    t(f, (4, [[0, 1], [2, 3]]), False)
