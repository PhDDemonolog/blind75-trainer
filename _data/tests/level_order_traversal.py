from lib import *
import copy, inspect


def run(t, m):
    for vals, exp in [([3, 9, 20, None, None, 15, 7], [[3], [9, 20], [15, 7]]), ([1], [[1]]), ([], []),
                      ([1, 2, 3, 4, None, None, 5], [[1], [2, 3], [4, 5]]), ([1, 2, None, 3], [[1], [2], [3]])]:
        t.eq(lambda v=vals: m.level_order(build_tree(v)), exp, f"root = {vals}")
