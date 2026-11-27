from lib import *
import copy, inspect


def run(t, m):
    f = m.climb_stairs
    t(f, (1,), 1)
    t(f, (2,), 2)
    t(f, (3,), 3)
    t(f, (5,), 8)
    t(f, (10,), 89)
    t(f, (45,), 1836311903)
