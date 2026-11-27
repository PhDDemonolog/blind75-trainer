from lib import *
import copy, inspect


def run(t, m):
    f = m.max_area
    t(f, ([1, 8, 6, 2, 5, 4, 8, 3, 7],), 49)
    t(f, ([1, 1],), 1)
    t(f, ([4, 3, 2, 1, 4],), 16)
    t(f, ([1, 2, 1],), 2)
    t(f, ([2, 3, 10, 5, 7, 8, 9],), 36)
    t(f, (list(range(1, 50001)),), 625000000)
