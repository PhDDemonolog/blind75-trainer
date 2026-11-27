from lib import *
import copy, inspect


def run(t, m):
    f = m.coin_change
    t(f, ([1, 2, 5], 11), 3)
    t(f, ([2], 3), -1)
    t(f, ([1], 0), 0)
    t(f, ([186, 419, 83, 408], 6249), 20)
    t(f, ([2, 5, 10, 1], 27), 4)
    t(f, ([3, 7], 5), -1)
    t(f, ([1, 3, 4], 6), 2)
