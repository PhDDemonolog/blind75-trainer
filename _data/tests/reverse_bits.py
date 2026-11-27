from lib import *
import copy, inspect


def run(t, m):
    f = m.reverse_bits
    t(f, (43261596,), 964176192)
    t(f, (4294967293,), 3221225471)
    t(f, (0,), 0)
    t(f, (1,), 2147483648)
    t(f, (2147483648,), 1)
    t(f, (4294967295,), 4294967295)
