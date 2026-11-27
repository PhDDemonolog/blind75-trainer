from lib import *
import copy, inspect


def run(t, m):
    f = m.find_words
    B1 = [["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]]
    t(f, (B1, ["oath", "pea", "eat", "rain"]), ["eat", "oath"], norm=sorted)
    t(f, ([["a", "b"], ["c", "d"]], ["abcb"]), [], norm=sorted)
    t(f, ([["a"]], ["a"]), ["a"], norm=sorted)
    t(f, ([["a", "a"]], ["aaa"]), [], norm=sorted)
    t(f, ([["a", "b"], ["c", "d"]], ["ab", "cb", "ad", "bd", "ac", "ca", "da", "bc", "db", "adcb", "dabc", "abb", "acb"]),
      ["ab", "ac", "bd", "ca", "db"], norm=sorted)
    t(f, ([["o", "a", "a"]], ["aa", "a"]), ["a", "aa"], norm=sorted)
