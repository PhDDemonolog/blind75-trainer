"""
#35 · Serialize and Deserialize Binary Tree · Hard
https://leetcode.com/problems/serialize-and-deserialize-binary-tree/

Реализуйте класс Codec:
  serialize(root) — превращает бинарное дерево в строку;
  deserialize(data) — восстанавливает дерево из строки.
Формат строки — на ваш выбор. deserialize вызывается на другом экземпляре Codec.
Значения могут быть отрицательными и повторяться.

    deserialize(serialize([1, 2, 3, None, None, 4, 5]))  ->  [1, 2, 3, None, None, 4, 5]

Дерево в примерах записано как на LeetCode: обход по уровням, None — пустой ребёнок.
"""
from typing import Optional
from lib import TreeNode


class Codec:
    def serialize(self, root: Optional[TreeNode]) -> str:
        pass

    def deserialize(self, data: str) -> Optional[TreeNode]:
        pass
