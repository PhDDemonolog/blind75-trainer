"""
#24 · Reorder List · Medium
https://leetcode.com/problems/reorder-list/

Дан список L0 -> L1 -> ... -> Ln. Переставьте узлы на месте в порядке
L0 -> Ln -> L1 -> Ln-1 -> L2 -> ...  Функция ничего не возвращает,
менять значения узлов нельзя — только указатели.

    head = [1, 2, 3, 4]     ->  [1, 4, 2, 3]
    head = [1, 2, 3, 4, 5]  ->  [1, 5, 2, 4, 3]

Ожидается O(1) доп. памяти.
"""
from typing import Optional
from lib import ListNode


def reorder_list(head: Optional[ListNode]) -> None:
    pass
