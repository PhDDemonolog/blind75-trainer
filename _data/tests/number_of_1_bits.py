from lib import *
import copy, inspect


def run(t, m):
    f = m.hamming_weight
    t(f, (11,), 3)
    t(f, (128,), 1)
    t(f, (2147483645,), 30)
    t(f, (0,), 0)
    t(f, (1,), 1)
    t(f, (4294967295,), 32)
