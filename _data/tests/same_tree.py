from lib import *
import copy, inspect


def run(t, m):
    for a, b, exp in [([1, 2, 3], [1, 2, 3], True), ([1, 2], [1, None, 2], False), ([1, 2, 1], [1, 1, 2], False),
                      ([], [], True), ([1], [], False), ([0], [0], True)]:
        t.eq(lambda a=a, b=b: m.is_same_tree(build_tree(a), build_tree(b)), exp, f"p = {a}, q = {b}")
