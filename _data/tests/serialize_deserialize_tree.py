from lib import *
import copy, inspect


def run(t, m):
    def rt(vals):
        data = m.Codec().serialize(build_tree(vals))
        if not isinstance(data, str):
            return f"serialize вернул {type(data).__name__}, а не str"
        return tree_to_list(m.Codec().deserialize(data))

    for vals in [[1, 2, 3, None, None, 4, 5], [], [1], [-1, -2, -3], [1, 1, 1, None, 1], [1000, -1000, None, 7],
                 [1, None, 2, None, 3, None, 4]]:
        t.eq(lambda v=vals: rt(v), vals, f"deserialize(serialize({vals}))")
