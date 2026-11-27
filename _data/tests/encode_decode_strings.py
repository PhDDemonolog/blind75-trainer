from lib import *
import copy, inspect


def run(t, m):
    def rt(strs):
        enc = m.Codec().encode(list(strs))
        if not isinstance(enc, str):
            return f"encode вернул {type(enc).__name__}, а не str"
        return m.Codec().decode(enc)

    for s in [["lint", "code", "love", "you"], ["we", "say", ":", "yes"], [], [""], ["", ""],
              ["a#b", "3#x", "#", "12#"], ["a,b", ",", ", ,"], ["привет", "日本", "🙂"], ["0", "10", "100#"]]:
        t.eq(lambda s=s: rt(s), s, f"decode(encode({s!r}))")
