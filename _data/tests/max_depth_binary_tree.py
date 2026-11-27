from lib import *
import copy, inspect


def run(t, m):
    for vals, exp in [([3, 9, 20, None, None, 15, 7], 3), ([1, None, 2], 2), ([], 0), ([1], 1),
                      ([1, 2, None, 3, None, 4], 4)]:
        t.eq(lambda v=vals: m.max_depth(build_tree(v)), exp, f"root = {vals}")
