from lib import *
import copy, inspect


def run(t, m):
    def sz(mat):
        mat = copy.deepcopy(mat)
        m.set_zeroes(mat)
        return mat

    for mat, exp in [([[1, 1, 1], [1, 0, 1], [1, 1, 1]], [[1, 0, 1], [0, 0, 0], [1, 0, 1]]),
                     ([[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]], [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]]),
                     ([[1]], [[1]]), ([[0]], [[0]]), ([[1, 0]], [[0, 0]]), ([[1], [0]], [[0], [0]]),
                     ([[1, 2], [3, 4]], [[1, 2], [3, 4]])]:
        t.eq(lambda a=mat: sz(a), exp, f"matrix = {mat} (проверяется матрица после вызова)")
