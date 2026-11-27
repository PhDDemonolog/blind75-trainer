from lib import *
import copy, inspect


def run(t, m):
    f = m.insert
    t(f, ([[1, 3], [6, 9]], [2, 5]), [[1, 5], [6, 9]], norm=as_lists)
    t(f, ([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]), [[1, 2], [3, 10], [12, 16]], norm=as_lists)
    t(f, ([], [5, 7]), [[5, 7]], norm=as_lists)
    t(f, ([[1, 5]], [6, 8]), [[1, 5], [6, 8]], norm=as_lists)
    t(f, ([[3, 5]], [1, 2]), [[1, 2], [3, 5]], norm=as_lists)
    t(f, ([[1, 5]], [2, 3]), [[1, 5]], norm=as_lists)
    t(f, ([[1, 5]], [5, 7]), [[1, 7]], norm=as_lists)
