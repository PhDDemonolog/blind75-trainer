from lib import *
import copy, inspect


def run(t, m):
    for vals, exp in [([4, 2, 7, 1, 3, 6, 9], [4, 7, 2, 9, 6, 3, 1]), ([2, 1, 3], [2, 3, 1]), ([], []), ([1], [1]),
                      ([1, 2], [1, None, 2]), ([1, 2, None, 3], [1, None, 2, None, 3])]:
        t.eq(lambda v=vals: tree_to_list(m.invert_tree(build_tree(v))), exp, f"root = {vals}")
