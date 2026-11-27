from lib import *
import copy, inspect


def run(t, m):
    f = m.contains_duplicate
    t(f, ([1, 2, 3, 1],), True)
    t(f, ([1, 2, 3, 4],), False)
    t(f, ([1, 1, 1, 3, 3, 4, 3, 2, 4, 2],), True)
    t(f, ([],), False)
    t(f, ([5],), False)
    t(f, ([-1, -1],), True)
    t(f, (list(range(100000)),), False)
