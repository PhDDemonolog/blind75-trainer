from lib import *
import copy, inspect


def run(t, m):
    f = m.max_sub_array
    t(f, ([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6)
    t(f, ([1],), 1)
    t(f, ([5, 4, -1, 7, 8],), 23)
    t(f, ([-3, -1, -2],), -1)
    t(f, ([-1],), -1)
    t(f, ([0, -1],), 0)
    t(f, (list(range(-5000, 5000)),), 12497500)
