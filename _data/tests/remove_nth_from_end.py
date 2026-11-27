from lib import *
import copy, inspect


def run(t, m):
    for vals, n, exp in [([1, 2, 3, 4, 5], 2, [1, 2, 3, 5]), ([1], 1, []), ([1, 2], 1, [1]), ([1, 2], 2, [2]),
                         ([1, 2, 3], 3, [2, 3]), ([1, 2, 3, 4], 1, [1, 2, 3])]:
        t.eq(lambda v=vals, n=n: to_list(m.remove_nth_from_end(build_list(v), n)), exp, f"head = {vals}, n = {n}")
