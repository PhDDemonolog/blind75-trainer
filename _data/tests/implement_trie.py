from lib import *
import copy, inspect


def run(t, m):
    t.eq(lambda: run_ops(m.Trie, ["Trie", "insert", "search", "search", "starts_with", "insert", "search"],
                        [[], ["apple"], ["apple"], ["app"], ["app"], ["app"], ["app"]]),
         [None, None, True, False, True, None, True], "insert apple, search apple/app, starts_with app, insert app, search app")
    t.eq(lambda: run_ops(m.Trie, ["Trie", "insert", "search", "starts_with", "search", "insert", "search", "starts_with"],
                        [[], ["a"], ["a"], ["b"], ["ab"], ["ab"], ["ab"], ["a"]]),
         [None, None, True, False, False, None, True, True], "insert a, search a, starts_with b, search ab, insert ab, ...")
    t.eq(lambda: run_ops(m.Trie, ["Trie", "search", "starts_with", "insert", "search", "starts_with", "starts_with"],
                        [[], ["x"], ["x"], ["hello"], ["hell"], ["hell"], ["helloo"]]),
         [None, False, False, None, False, True, False], "пустое дерево, затем hello: search hell, starts_with hell/helloo")
