from lib import *
import copy, inspect


def run(t, m):
    def rv(vals):
        return to_list(m.reverse_list(build_list(vals)))

    for vals, exp in [([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]), ([1, 2], [2, 1]), ([7], [7]), ([], []), ([3, 3, 1], [1, 3, 3])]:
        t.eq(lambda v=vals: rv(v), exp, f"head = {vals}")
