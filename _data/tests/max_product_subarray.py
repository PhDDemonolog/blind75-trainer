from lib import *
import copy, inspect


def run(t, m):
    f = m.max_product
    t(f, ([2, 3, -2, 4],), 6)
    t(f, ([-2, 0, -1],), 0)
    t(f, ([-2, 3, -4],), 24)
    t(f, ([-2],), -2)
    t(f, ([0, 2],), 2)
    t(f, ([-1, -2, -3, 0],), 6)
    t(f, ([2, -5, -2, -4, 3],), 24)
