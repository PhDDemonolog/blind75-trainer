from lib import *
import copy, inspect


def run(t, m):
    for vals, exp in [([2, 1, 3], True), ([5, 1, 4, None, None, 3, 6], False), ([5, 4, 6, None, None, 3, 7], False),
                      ([2, 2, 2], False), ([1], True), ([], True), ([-2147483648, None, 2147483647], True),
                      ([3, 1, 5, 0, 2, 4, 6], True)]:
        t.eq(lambda v=vals: m.is_valid_bst(build_tree(v)), exp, f"root = {vals}")
