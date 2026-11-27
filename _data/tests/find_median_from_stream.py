from lib import *
import copy, inspect


def run(t, m):
    t.eq(lambda: run_ops(m.MedianFinder, ["MedianFinder", "add_num", "add_num", "find_median", "add_num", "find_median"],
                        [[], [1], [2], [], [3], []]),
         [None, None, None, 1.5, None, 2.0], "add 1, 2 -> 1.5; add 3 -> 2.0")
    t.eq(lambda: run_ops(m.MedianFinder, ["MedianFinder", "add_num", "find_median", "add_num", "find_median", "add_num", "find_median",
                                          "add_num", "find_median", "add_num", "find_median"],
                        [[], [-1], [], [-2], [], [-3], [], [-4], [], [-5], []]),
         [None, None, -1, None, -1.5, None, -2, None, -2.5, None, -3], "add -1..-5, медиана после каждого")
    t.eq(lambda: run_ops(m.MedianFinder, ["MedianFinder", "add_num", "add_num", "add_num", "add_num", "find_median"],
                        [[], [5], [5], [1], [9], []]),
         [None, None, None, None, None, 5.0], "add 5, 5, 1, 9 -> 5.0")

    def stream():
        import bisect
        mf = m.MedianFinder()
        vals = []
        for i in range(50000):
            x = (i * 7919) % 10007
            mf.add_num(x)
            bisect.insort(vals, x)
            got = mf.find_median()
            n = len(vals)
            exp = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
            if got != exp:
                return f"после {n} чисел: ожидалось {exp}, получено {got!r}"
        return "OK"

    t.eq(stream, "OK", "50000 add_num + find_median после каждого (производительность)")
