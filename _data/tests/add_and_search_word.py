from lib import *
import copy, inspect


def run(t, m):
    t.eq(lambda: run_ops(m.WordDictionary, ["WordDictionary", "add_word", "add_word", "add_word", "search", "search", "search", "search"],
                        [[], ["bad"], ["dad"], ["mad"], ["pad"], ["bad"], [".ad"], ["b.."]]),
         [None, None, None, None, False, True, True, True], "add bad/dad/mad; search pad, bad, .ad, b..")
    t.eq(lambda: run_ops(m.WordDictionary, ["WordDictionary", "search"], [[], ["."]]),
         [None, False], "пустой словарь: search('.')")
    t.eq(lambda: run_ops(m.WordDictionary, ["WordDictionary", "add_word", "search", "search", "search"],
                        [[], ["a"], ["."], ["a."], [".."]]),
         [None, None, True, False, False], "add a; search '.', 'a.', '..'")
    t.eq(lambda: run_ops(m.WordDictionary, ["WordDictionary", "add_word", "add_word", "search", "search", "search", "search"],
                        [[], ["ab"], ["abc"], ["a."], [".b"], ["..."], ["."]]),
         [None, None, None, True, True, True, False], "add ab, abc; search 'a.', '.b', '...', '.'")
