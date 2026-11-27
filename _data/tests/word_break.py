from lib import *
import copy, inspect


def run(t, m):
    f = m.word_break
    t(f, ("leetcode", ["leet", "code"]), True)
    t(f, ("applepenapple", ["apple", "pen"]), True)
    t(f, ("catsandog", ["cats", "dog", "sand", "and", "cat"]), False)
    t(f, ("a", ["b"]), False)
    t(f, ("aaaaaaa", ["aaaa", "aaa"]), True)
    t(f, ("cars", ["car", "ca", "rs"]), True)
    t(f, ("a" * 40 + "b", ["a", "aa", "aaa", "aaaa", "aaaaa"]), False)
