from lib import *
import copy, inspect


def run(t, m):
    f = m.count_substrings
    t(f, ("abc",), 3)
    t(f, ("aaa",), 6)
    t(f, ("a",), 1)
    t(f, ("abba",), 6)
    t(f, ("racecar",), 10)
    t(f, ("aba",), 4)
