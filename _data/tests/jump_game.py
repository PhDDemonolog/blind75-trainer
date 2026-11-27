from lib import *
import copy, inspect


def run(t, m):
    f = m.can_jump
    t(f, ([2, 3, 1, 1, 4],), True)
    t(f, ([3, 2, 1, 0, 4],), False)
    t(f, ([0],), True)
    t(f, ([1, 0, 1],), False)
    t(f, ([2, 0, 0],), True)
    t(f, (list(range(30, -1, -1)) + [0],), False)
