from lib import *
import copy, inspect


def run(t, m):
    f = m.is_palindrome
    t(f, ("A man, a plan, a canal: Panama",), True)
    t(f, ("race a car",), False)
    t(f, (" ",), True)
    t(f, ("0P",), False)
    t(f, ("a.",), True)
    t(f, ("ab_a",), True)
    t(f, ("Aa",), True)
