from lib import *
import copy, inspect


def run(t, m):
    def check(words):
        got = m.alien_order(list(words))
        if not isinstance(got, str):
            return f"ожидалась строка, получено {got!r}"
        letters = set("".join(words))
        if sorted(got) != sorted(letters):
            return f"{got!r}: должны быть все буквы {''.join(sorted(letters))!r}, каждая ровно один раз"
        pos = {c: i for i, c in enumerate(got)}
        for a, b in zip(words, words[1:]):
            for x, y in zip(a, b):
                if x != y:
                    if pos[x] > pos[y]:
                        return f"{got!r}: нарушен порядок {x!r} < {y!r} (из пары {a!r}, {b!r})"
                    break
        return "корректный порядок"

    for w in [["wrt", "wrf", "er", "ett", "rftt"], ["z", "x"], ["z", "z"], ["abc"], ["ab", "adc"], ["ac", "ab", "zc", "zb"]]:
        t.eq(lambda w=w: check(w), "корректный порядок", f"alien_order({w}) — проверка порядка")
    for w in [["z", "x", "z"], ["abc", "ab"], ["a", "b", "a"]]:
        t.eq(lambda w=w: m.alien_order(list(w)), "", f"alien_order({w}) — противоречие")
