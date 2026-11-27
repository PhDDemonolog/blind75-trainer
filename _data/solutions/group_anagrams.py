# O(n * k) время (k — длина строки, ключ из счётчиков), O(n * k) память
from collections import defaultdict
from typing import List


def group_anagrams(strs: List[str]) -> List[List[str]]:
    groups = defaultdict(list)
    for s in strs:
        key = [0] * 26
        for ch in s:
            key[ord(ch) - ord("a")] += 1
        groups[tuple(key)].append(s)
    return list(groups.values())
