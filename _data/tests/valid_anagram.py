from lib import *
import copy, inspect


def run(t, m):
    f = m.is_anagram
    t(f, ("anagram", "nagaram"), True)
    t(f, ("rat", "car"), False)
    t(f, ("a", "ab"), False)
    t(f, ("", ""), True)
    t(f, ("aacc", "ccac"), False)
    t(f, ("ab", "ba"), True)
