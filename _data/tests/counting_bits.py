from lib import *
import copy, inspect


def run(t, m):
    f = m.count_bits
    t(f, (2,), [0, 1, 1])
    t(f, (5,), [0, 1, 1, 2, 1, 2])
    t(f, (0,), [0])
    t(f, (1,), [0, 1])
    t(f, (8,), [0, 1, 1, 2, 1, 2, 2, 3, 1])
