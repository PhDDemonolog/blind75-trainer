from lib import *
import copy, inspect


def run(t, m):
    f = m.longest_common_subsequence
    t(f, ("abcde", "ace"), 3)
    t(f, ("abc", "abc"), 3)
    t(f, ("abc", "def"), 0)
    t(f, ("bsbininm", "jmjkbkjkv"), 1)
    t(f, ("ezupkr", "ubmrapg"), 2)
    t(f, ("x" * 25, "y" * 25), 0)
