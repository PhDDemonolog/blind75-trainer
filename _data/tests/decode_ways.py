from lib import *
import copy, inspect


def run(t, m):
    f = m.num_decodings
    t(f, ("12",), 2)
    t(f, ("226",), 3)
    t(f, ("06",), 0)
    t(f, ("0",), 0)
    t(f, ("10",), 1)
    t(f, ("100",), 0)
    t(f, ("2101",), 1)
    t(f, ("27",), 1)
    t(f, ("11106",), 2)
    t(f, ("1" * 40,), 165580141)
