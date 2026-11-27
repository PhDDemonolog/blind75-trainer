from lib import *
import copy, inspect


def run(t, m):
    f = m.get_sum
    t(f, (1, 2), 3)
    t(f, (2, 3), 5)
    t(f, (-1, 1), 0)
    t(f, (-2, -3), -5)
    t(f, (0, 0), 0)
    t(f, (-12, 7), -5)
    t(f, (1000, -1000), 0)
    t(f, (5, -9), -4)

    def banned():
        import io, textwrap, tokenize
        try:
            src = textwrap.dedent(inspect.getsource(m.get_sum))
        except Exception as e:
            return f"не удалось прочитать исходник: {e}"
        bad = set()
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.OP and tok.string in ("+", "-", "+=", "-="):
                bad.add(tok.string)
            if tok.type == tokenize.NAME and tok.string == "sum":
                bad.add(tok.string)
        return sorted(bad)

    t.eq(banned, [], "в коде get_sum нет +, -, +=, -=, sum (найденные запрещённые операторы)")
