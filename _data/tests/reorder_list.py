from lib import *
import copy, inspect


def run(t, m):
    def ro(vals):
        head = build_list(vals)
        m.reorder_list(head)
        return to_list(head)

    for vals, exp in [([1, 2, 3, 4], [1, 4, 2, 3]), ([1, 2, 3, 4, 5], [1, 5, 2, 4, 3]), ([1], [1]), ([1, 2], [1, 2]),
                      ([1, 2, 3], [1, 3, 2]), ([1, 2, 3, 4, 5, 6], [1, 6, 2, 5, 3, 4])]:
        t.eq(lambda v=vals: ro(v), exp, f"head = {vals} (проверяется список после вызова)")
