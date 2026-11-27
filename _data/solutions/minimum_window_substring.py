# O(|s| + |t|) время, O(k) память
from collections import Counter


def min_window(s: str, t: str) -> str:
    need = Counter(t)
    window = {}
    have, required = 0, len(need)
    best = (float("inf"), 0, 0)
    left = 0
    for right, ch in enumerate(s):
        window[ch] = window.get(ch, 0) + 1
        if ch in need and window[ch] == need[ch]:
            have += 1
        while have == required:
            if right - left + 1 < best[0]:
                best = (right - left + 1, left, right + 1)
            c = s[left]
            window[c] -= 1
            if c in need and window[c] < need[c]:
                have -= 1
            left += 1
    return s[best[1]:best[2]] if best[0] != float("inf") else ""
