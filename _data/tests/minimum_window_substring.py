from lib import *
import copy, inspect


def run(t, m):
    f = m.min_window
    t(f, ("ADOBECODEBANC", "ABC"), "BANC")
    t(f, ("a", "a"), "a")
    t(f, ("a", "aa"), "")
    t(f, ("bba", "ab"), "ba")
    t(f, ("ab", "b"), "b")
    t(f, ("aa", "aa"), "aa")
    t(f, ("abc", "d"), "")
