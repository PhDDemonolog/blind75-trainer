from lib import *
import copy, inspect


def run(t, m):
    f = m.unique_paths
    t(f, (3, 7), 28)
    t(f, (3, 2), 3)
    t(f, (1, 1), 1)
    t(f, (1, 10), 1)
    t(f, (10, 10), 48620)
    t(f, (17, 17), 601080390)
