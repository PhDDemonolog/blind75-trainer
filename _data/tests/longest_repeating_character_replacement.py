from lib import *
import copy, inspect


def run(t, m):
    f = m.character_replacement
    t(f, ("ABAB", 2), 4)
    t(f, ("AABABBA", 1), 4)
    t(f, ("A", 0), 1)
    t(f, ("AAAA", 0), 4)
    t(f, ("ABCDE", 1), 2)
    t(f, ("ABBB", 2), 4)
    t(f, ("ABAA", 0), 2)
