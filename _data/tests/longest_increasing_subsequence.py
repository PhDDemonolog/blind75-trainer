from lib import *
import copy, inspect


def run(t, m):
    f = m.length_of_lis
    t(f, ([10, 9, 2, 5, 3, 7, 101, 18],), 4)
    t(f, ([0, 1, 0, 3, 2, 3],), 4)
    t(f, ([7, 7, 7, 7],), 1)
    t(f, ([1],), 1)
    t(f, ([4, 10, 4, 3, 8, 9],), 3)
    t(f, ([-2, -1],), 2)
    t(f, ([5, 4, 3, 2, 1],), 1)
