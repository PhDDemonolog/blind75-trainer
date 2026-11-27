from lib import *
import copy, inspect


def run(t, m):
    f = m.is_valid
    t(f, ("()",), True)
    t(f, ("()[]{}",), True)
    t(f, ("(]",), False)
    t(f, ("([])",), True)
    t(f, ("([)]",), False)
    t(f, ("]",), False)
    t(f, ("((",), False)
    t(f, ("{[]}",), True)
