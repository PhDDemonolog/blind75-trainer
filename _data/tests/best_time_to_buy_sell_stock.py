from lib import *
import copy, inspect


def run(t, m):
    f = m.max_profit
    t(f, ([7, 1, 5, 3, 6, 4],), 5)
    t(f, ([7, 6, 4, 3, 1],), 0)
    t(f, ([1],), 0)
    t(f, ([2, 4, 1],), 2)
    t(f, ([3, 2, 6, 5, 0, 3],), 4)
    t(f, ([1, 2],), 1)
    t(f, (list(range(100000, 0, -1)),), 0)
