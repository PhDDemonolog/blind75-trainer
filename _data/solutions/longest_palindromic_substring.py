# O(n^2) время, O(1) память
def longest_palindrome(s: str) -> str:
    best_l, best_r = 0, 0
    for center in range(2 * len(s) - 1):
        l = center // 2
        r = l + center % 2
        while l >= 0 and r < len(s) and s[l] == s[r]:
            l -= 1
            r += 1
        if r - l - 1 > best_r - best_l:
            best_l, best_r = l + 1, r
    return s[best_l:best_r]
