from lib import *
import copy, inspect


def run(t, m):
    f = m.exist
    B = [["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]]
    t(f, (B, "ABCCED"), True)
    t(f, (B, "SEE"), True)
    t(f, (B, "ABCB"), False)
    t(f, ([["a"]], "a"), True)
    t(f, ([["a", "a"]], "aaa"), False)
    t(f, ([["a", "b"], ["c", "d"]], "abdc"), True)
    t(f, ([["a", "b"], ["c", "d"]], "abcd"), False)
    t(f, ([["C", "A", "A"], ["A", "A", "A"], ["B", "C", "D"]], "AAB"), True)
