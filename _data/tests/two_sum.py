from lib import *
import copy, inspect


def run(t, m):
    f = m.two_sum
    t(f, ([2, 7, 11, 15], 9), [0, 1], norm=sorted)
    t(f, ([3, 2, 4], 6), [1, 2], norm=sorted)
    t(f, ([3, 3], 6), [0, 1], norm=sorted)
    t(f, ([-1, -2, -3, -4, -5], -8), [2, 4], norm=sorted)
    t(f, ([0, 4, 3, 0], 0), [0, 3], norm=sorted)
    t(f, (list(range(1, 20001)), 39999), [19998, 19999], norm=sorted)
