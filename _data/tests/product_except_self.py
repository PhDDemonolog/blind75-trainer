from lib import *
import copy, inspect


def run(t, m):
    f = m.product_except_self
    t(f, ([1, 2, 3, 4],), [24, 12, 8, 6])
    t(f, ([-1, 1, 0, -3, 3],), [0, 0, 9, 0, 0])
    t(f, ([0, 0, 2],), [0, 0, 0])
    t(f, ([2, 3],), [3, 2])
    t(f, ([5, 0],), [0, 5])
    t(f, ([-2, -3, 4],), [-12, -8, 6])
