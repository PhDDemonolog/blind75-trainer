from lib import *
import copy, inspect


def run(t, m):
    for vals, pos, exp in [([3, 2, 0, -4], 1, True), ([1, 2], 0, True), ([1], -1, False), ([], -1, False),
                           ([1], 0, True), ([1, 2, 3, 4], -1, False), ([1, 2, 3, 4, 5], 4, True)]:
        t.eq(lambda v=vals, p=pos: m.has_cycle(build_list(v, p)), exp, f"head = {vals}, pos = {pos}")
