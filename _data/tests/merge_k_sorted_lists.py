from lib import *
import copy, inspect


def run(t, m):
    for ls, exp in [([[1, 4, 5], [1, 3, 4], [2, 6]], [1, 1, 2, 3, 4, 4, 5, 6]), ([], []), ([[]], []),
                    ([[], [1], []], [1]), ([[2], [1]], [1, 2]), ([[-1, 5, 11], [6, 10], [-2]], [-2, -1, 5, 6, 10, 11])]:
        t.eq(lambda ls=ls: to_list(m.merge_k_lists([build_list(x) for x in ls])), exp, f"lists = {ls}")
