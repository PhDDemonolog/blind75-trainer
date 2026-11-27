from lib import *
import copy, inspect


def run(t, m):
    def lp(s, n):
        got = m.longest_palindrome(s)
        if not isinstance(got, str):
            return f"ожидалась строка, получено {got!r}"
        if got not in s:
            return f"{got!r} — не подстрока s"
        if got != got[::-1]:
            return f"{got!r} — не палиндром"
        if len(got) != n:
            return f"{got!r}: длина {len(got)}, а максимальная — {n}"
        return "OK"

    for s, n in [("babad", 3), ("cbbd", 2), ("a", 1), ("ac", 1), ("racecar", 7), ("forgeeksskeegfor", 10), ("aaaa", 4), ("abacdfgdcaba", 3)]:
        t.eq(lambda s=s, n=n: lp(s, n), "OK", f"longest_palindrome({s!r}) — палиндром длины {n}")
