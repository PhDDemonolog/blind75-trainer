from lib import *
import copy, inspect


def run(t, m):
    f = m.group_anagrams
    t(f, (["eat", "tea", "tan", "ate", "nat", "bat"],), [["bat"], ["nat", "tan"], ["ate", "eat", "tea"]], norm=srt2)
    t(f, ([""],), [[""]], norm=srt2)
    t(f, (["a"],), [["a"]], norm=srt2)
    t(f, (["", ""],), [["", ""]], norm=srt2)
    t(f, (["ab", "ba", "abc", "cab", "bca", "x"],), [["ab", "ba"], ["abc", "cab", "bca"], ["x"]], norm=srt2)
    t(f, (["ddddddddddg", "dgggggggggg"],), [["ddddddddddg"], ["dgggggggggg"]], norm=srt2)
