from lib import *
import copy, inspect


def run(t, m):
    f = m.longest_consecutive
    t(f, ([100, 4, 200, 1, 3, 2],), 4)
    t(f, ([0, 3, 7, 2, 5, 8, 4, 6, 0, 1],), 9)
    t(f, ([],), 0)
    t(f, ([1, 2, 0, 1],), 3)
    t(f, ([-1, -2, 5],), 2)
    t(f, ([9],), 1)
    t(f, (list(range(100000, 0, -1)),), 100000)
