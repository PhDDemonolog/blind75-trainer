"""
#7 · Encode and Decode Strings · Medium · LeetCode Premium
https://leetcode.com/problems/encode-and-decode-strings/

Реализуйте класс Codec:
  encode(strs) — превращает список строк в одну строку;
  decode(s)    — восстанавливает исходный список.
Строки могут содержать любые символы, включая разделители, цифры и юникод.
decode вызывается на другом экземпляре Codec, поэтому хранить состояние нельзя.

    decode(encode(["lint", "code", "love", "you"]))  ->  ["lint", "code", "love", "you"]
    decode(encode([]))  ->  []        decode(encode([""]))  ->  [""]
"""
from typing import List


class Codec:
    def encode(self, strs: List[str]) -> str:
        pass

    def decode(self, s: str) -> List[str]:
        pass
