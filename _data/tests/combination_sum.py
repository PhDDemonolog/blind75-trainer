from lib import *
import copy, inspect


def run(t, m):
    f = m.combination_sum
    t(f, ([2, 3, 6, 7], 7), [[2, 2, 3], [7]], norm=srt2)
    t(f, ([2, 3, 5], 8), [[2, 2, 2, 2], [2, 3, 3], [3, 5]], norm=srt2)
    t(f, ([2], 1), [], norm=srt2)
    t(f, ([1], 1), [[1]], norm=srt2)
    t(f, ([1], 2), [[1, 1]], norm=srt2)
    t(f, ([7, 3, 2], 10), [[2, 2, 2, 2, 2], [2, 2, 3, 3], [3, 7]], norm=srt2)
    t(f, ([5, 10], 3), [], norm=srt2)
