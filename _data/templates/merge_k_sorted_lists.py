"""
#22 · Merge k Sorted Lists · Hard
https://leetcode.com/problems/merge-k-sorted-lists/

Дан массив из k отсортированных связных списков. Слейте их в один
отсортированный список и верните его голову.

    lists = [[1, 4, 5], [1, 3, 4], [2, 6]]  ->  [1, 1, 2, 3, 4, 4, 5, 6]
    lists = []                              ->  []
    lists = [[]]                            ->  []

Ожидается O(N log k), N — общее число узлов.
"""
from typing import List, Optional
from lib import ListNode


def merge_k_lists(lists: List[Optional[ListNode]]) -> Optional[ListNode]:
    pass
