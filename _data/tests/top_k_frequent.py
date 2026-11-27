from lib import *
import copy, inspect


def run(t, m):
    f = m.top_k_frequent
    t(f, ([1, 1, 1, 2, 2, 3], 2), [1, 2], norm=sorted)
    t(f, ([1], 1), [1], norm=sorted)
    t(f, ([4, 1, -1, 2, -1, 2, 3], 2), [-1, 2], norm=sorted)
    t(f, ([5, 5, 5, 6, 6, 7, 7, 7, 7], 1), [7], norm=sorted)
    t(f, ([1, 2, 3], 3), [1, 2, 3], norm=sorted)
    t(f, ([3, 0, 1, 0], 1), [0], norm=sorted)
