"""
#48 · Alien Dictionary · Hard · LeetCode Premium
https://leetcode.com/problems/alien-dictionary/

Инопланетный язык использует латинские буквы в неизвестном порядке. Дан список слов
words, отсортированный по правилам этого языка. Верните строку из всех различных букв,
встречающихся в words, в порядке, согласованном с сортировкой. Если порядок
противоречив — верните "". Если подходит несколько ответов — любой.

    words = ["wrt", "wrf", "er", "ett", "rftt"]  ->  "wertf"
    words = ["z", "x", "z"]                      ->  ""
    words = ["abc", "ab"]                        ->  ""   (префикс не может идти после слова)
"""
from typing import List


def alien_order(words: List[str]) -> str:
    pass
