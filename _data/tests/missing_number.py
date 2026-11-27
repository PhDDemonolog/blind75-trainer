from lib import *
import copy, inspect


def run(t, m):
    f = m.missing_number
    t(f, ([3, 0, 1],), 2)
    t(f, ([0, 1],), 2)
    t(f, ([9, 6, 4, 2, 3, 5, 7, 0, 1],), 8)
    t(f, ([0],), 1)
    t(f, ([1],), 0)
