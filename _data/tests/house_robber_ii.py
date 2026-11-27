from lib import *
import copy, inspect


def run(t, m):
    f = m.rob
    t(f, ([2, 3, 2],), 3)
    t(f, ([1, 2, 3, 1],), 4)
    t(f, ([1, 2, 3],), 3)
    t(f, ([1],), 1)
    t(f, ([1, 2],), 2)
    t(f, ([200, 3, 140, 20, 10],), 340)
    t(f, ([2, 1, 1, 2],), 3)
