from lib import *
import copy, inspect


def run(t, m):
    f = m.rob
    t(f, ([1, 2, 3, 1],), 4)
    t(f, ([2, 7, 9, 3, 1],), 12)
    t(f, ([0],), 0)
    t(f, ([5],), 5)
    t(f, ([2, 1, 1, 2],), 4)
    t(f, ([1, 2] * 50,), 100)
