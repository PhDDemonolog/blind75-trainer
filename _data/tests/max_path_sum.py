from lib import *
import copy, inspect


def run(t, m):
    for vals, exp in [([1, 2, 3], 6), ([-10, 9, 20, None, None, 15, 7], 42), ([-3], -3), ([-2, -1], -1), ([2, -1], 2),
                      ([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1], 48), ([1, -2, 3], 4)]:
        t.eq(lambda v=vals: m.max_path_sum(build_tree(v)), exp, f"root = {vals}")
