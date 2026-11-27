from lib import *
import copy, inspect


def run(t, m):
    f = m.length_of_longest_substring
    t(f, ("abcabcbb",), 3)
    t(f, ("bbbbb",), 1)
    t(f, ("pwwkew",), 3)
    t(f, ("",), 0)
    t(f, (" ",), 1)
    t(f, ("abba",), 2)
    t(f, ("dvdf",), 3)
    t(f, ("tmmzuxt",), 5)
