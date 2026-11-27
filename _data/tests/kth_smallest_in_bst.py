from lib import *
import copy, inspect


def run(t, m):
    for vals, k, exp in [([3, 1, 4, None, 2], 1, 1), ([5, 3, 6, 2, 4, None, None, 1], 3, 3), ([1], 1, 1),
                         ([2, 1, 3], 3, 3), ([5, 3, 6, 2, 4, None, None, 1], 6, 6), ([3, 1, 4, None, 2], 4, 4)]:
        t.eq(lambda v=vals, k=k: m.kth_smallest(build_tree(v), k), exp, f"root = {vals}, k = {k}")
