"""
#20 · Linked List Cycle · Easy
https://leetcode.com/problems/linked-list-cycle/

Дана голова связного списка. Верните True, если в списке есть цикл
(по указателям next можно вернуться в уже пройденный узел).

    [3, 2, 0, -4], хвост указывает на узел с индексом 1  ->  True
    [1], без цикла                                      ->  False

Ожидается O(1) памяти.
"""
from typing import Optional
from lib import ListNode


def has_cycle(head: Optional[ListNode]) -> bool:
    pass
