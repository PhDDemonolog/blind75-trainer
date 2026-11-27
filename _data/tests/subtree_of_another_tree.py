from lib import *
import copy, inspect


def run(t, m):
    for a, b, exp in [([3, 4, 5, 1, 2], [4, 1, 2], True), ([3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2], False),
                      ([12], [2], False), ([1, 1], [1], True), ([1], [1], True), ([1, 2, 3], [2, 3], False),
                      ([3, 4, 5, 1, None, 2], [3, 1, 2], False)]:
        t.eq(lambda a=a, b=b: m.is_subtree(build_tree(a), build_tree(b)), exp, f"root = {a}, sub_root = {b}")
