from lib import *
import copy, inspect


def run(t, m):
    for a, b, exp in [([1, 2, 4], [1, 3, 4], [1, 1, 2, 3, 4, 4]), ([], [], []), ([], [0], [0]),
                      ([5], [1, 2, 3], [1, 2, 3, 5]), ([-3, 1], [-2, 2], [-3, -2, 1, 2]), ([1, 1], [1], [1, 1, 1])]:
        t.eq(lambda a=a, b=b: to_list(m.merge_two_lists(build_list(a), build_list(b))), exp, f"list1 = {a}, list2 = {b}")
