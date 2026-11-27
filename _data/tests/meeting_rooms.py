from lib import *
import copy, inspect


def run(t, m):
    f = m.can_attend_meetings
    t(f, ([[0, 30], [5, 10], [15, 20]],), False)
    t(f, ([[7, 10], [2, 4]],), True)
    t(f, ([],), True)
    t(f, ([[1, 5], [5, 8]],), True)
    t(f, ([[1, 5], [4, 8]],), False)
    t(f, ([[9, 10], [4, 9], [4, 17]],), False)
