from lib import *
import copy, inspect


def run(t, m):
    f = m.find_min
    t(f, ([3, 4, 5, 1, 2],), 1)
    t(f, ([4, 5, 6, 7, 0, 1, 2],), 0)
    t(f, ([11, 13, 15, 17],), 11)
    t(f, ([1],), 1)
    t(f, ([2, 1],), 1)
    t(f, ([1, 2],), 1)
    t(f, ([5, 1, 2, 3, 4],), 1)
