from lib import *
import copy, inspect


def run(t, m):
    for pre, ino, exp in [([3, 9, 20, 15, 7], [9, 3, 15, 20, 7], [3, 9, 20, None, None, 15, 7]), ([-1], [-1], [-1]),
                          ([1, 2], [2, 1], [1, 2]), ([1, 2], [1, 2], [1, None, 2]),
                          ([1, 2, 4, 5, 3, 6], [4, 2, 5, 1, 6, 3], [1, 2, 3, 4, 5, 6]), ([3, 2, 1], [1, 2, 3], [3, 2, None, 1])]:
        t.eq(lambda p=pre, i=ino: tree_to_list(m.build_tree_pre_in(list(p), list(i))), exp, f"preorder = {pre}, inorder = {ino}")
