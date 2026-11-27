# Спека: локальный веб-тренажёр Blind 75 (Python)

Задача для исполнителя: собрать в этой папке среду для подготовки к алгоритмической секции.
Это локальное веб-приложение в духе LeetCode: список всех 75 задач, условие, редактор кода, кнопка запуска тестов,
подсказки, эталон, прогресс. Решения пишутся на Python и исполняются настоящим локальным Python 3.14.

Бэкенд — только stdlib (`http.server`), без pip-зависимостей. Фронтенд — один статический SPA без сборки
(ванильный JS, без npm). Редактор — CodeMirror 5 (python mode); его файлы один раз скачать с cdnjs и положить
в `static/vendor/`, чтобы приложение работало офлайн. Все тексты для пользователя (условия, подсказки, интерфейс,
README) — на русском; названия задач и идентификаторы — на английском.

## 1. Структура проекта

```
algo/
  algo.py                 точка входа: сервер + раннер тестов + служебные команды
  lib.py                  ListNode / TreeNode / Node + хелперы
  static/                 index.html, app.js, style.css, vendor/ (CodeMirror)
  README.md               короткая инструкция (как запустить, горячие клавиши)
  CLAUDE.md               правила для Claude в этой папке (см. §7)
  problems/<topic>/<slug>.py     решения пользователя (условие + заглушка); редактор в браузере пишет сюда же
  _data/
    meta.json             список задач: id, slug, title, difficulty, url, topic, topic_title, statement, hints[]
    templates/<slug>.py   нетронутая копия файла задачи (для reset)
    tests/<slug>.py       тесты
    solutions/<slug>.py   эталонное решение (спойлеры — поэтому спрятано в _data)
  .progress.json          прогресс (создаётся сервером)
  .attempts/              бэкапы решений при reset
```

Писать 225 файлов руками не надо: сделай генератор в scratchpad (банк задач в нескольких
текстовых/py-файлах → генерация `problems/`, `_data/*`). В проекте генератор и банк не оставлять.

## 2. Файл задачи (`problems/<topic>/<slug>.py`)

```python
"""
#3 · Two Sum · Easy
https://leetcode.com/problems/two-sum/

<условие на русском, 3–8 строк, с 1–2 примерами и ожидаемой сложностью, если она часть условия>

"""
from typing import List, Optional
from lib import ListNode          # только если используется в сигнатуре


def two_sum(nums: List[int], target: int) -> List[int]:
    pass
```

Имена функций/методов — snake_case (см. таблицу в §6). Для design-задач — класс с методами-заглушками.

## 3. `lib.py`

- `ListNode(val=0, next=None)`, `TreeNode(val=0, left=None, right=None)`, `Node(val=0, neighbors=None)` (граф), у всех `__repr__`.
- `build_list(vals, pos=-1)` (pos — индекс узла, на который замыкается хвост, для цикла), `to_list(head)`.
- `build_tree(vals)` / `tree_to_list(root)` — формат LeetCode (level-order с `None`, хвостовые `None` обрезаны).
- `find_node(root, val)`.
- `build_graph(adj)` (узлы 1..n, возвращает узел 1 или `None`), `graph_nodes(node) -> {val: node}`, `graph_to_adj(node)` (соседи отсортированы).
- Нормализаторы для сравнения: `srt2(x)` = sorted(sorted(i) for i in x); `rows(x)` = sorted(list(i) for i in x); `as_lists(x)`.
- Устойчивость: `to_list` / `tree_to_list` / `graph_to_adj` не падают на мусоре — утиная типизация (не `isinstance`),
  на неверном типе возвращают строку вида `"<не ListNode: ...>"`, на зацикливании (лимит 100000 узлов) — `"<цикл в списке>"`.

## 4. Тесты (`_data/tests/<slug>.py`)

```python
from lib import *
import copy, inspect

def run(t, m):          # m — модуль с решением (пользовательский или эталон)
    f = m.two_sum
    t(f, ([2, 7, 11, 15], 9), [0, 1], norm=sorted)
    t.eq(to_list(m.reverse_list(build_list([1, 2]))), [2, 1], "head = [1, 2]")
```

Объект `t` (класс в `algo.py`):
- `t(func, args_tuple, expected, norm=None)` — deepcopy аргументов, вызов, ловит исключение на кейс
  (traceback без фреймов харнесса), сравнивает `norm(got) == norm(expected)`; исключение внутри `norm` = провал.
  Описание кейса генерится само: `func(repr аргументов)`, каждый repr обрезается до ~120 символов.
- `t.eq(got, expected, desc)` — «сырое» сравнение, для списков/деревьев/in-place/классов/валидаторов.
- Считает total, копит провалы `{n, desc, expected, got, error}`. `None` от заглушки всегда должен давать провал
  (следи, чтобы не было кейсов, где `to_list(None) == []` — единственная проверка задачи).
- Условие хранится в двух местах из одного источника: в docstring файла задачи и в `meta.json` (`statement`) для UI.

По 5–8 кейсов на задачу: примеры LeetCode + граничные (пусто, один элемент, отрицательные, дубликаты).
Особые случаи — см. колонку «Тесты» в §6.

## 5. Приложение

### 5.1 Запуск

`python3 algo.py` — поднимает сервер на `http://127.0.0.1:8075` и открывает браузер (`--port`, `--no-browser`).
Слушать ТОЛЬКО 127.0.0.1: сервер исполняет произвольный код. Служебные команды: `algo.py selftest`
(все эталоны по всем тестам), `algo.py test X` (прогон одной задачи в терминале, `--ref` — эталон),
внутренняя `algo.py _run <slug> <target> <result.json>`.

### 5.2 Исполнение тестов

Тесты гоняются в дочернем процессе (`_run`) с таймаутом 10 c: бесконечный цикл → статус `tle`, сервер не виснет.
В дочернем: `sys.path.insert(0, ROOT)`, `sys.setrecursionlimit(5000)`, загрузка модуля по пути через importlib;
ошибка импорта/синтаксиса → статус `crash` с traceback. stdout пользователя (отладочные print) захватывается
и возвращается в UI (обрезать до ~20 КБ). Одновременно — не больше одного запуска на задачу.

### 5.3 API (JSON)

| Метод | Что делает |
|---|---|
| `GET /api/problems` | meta всех задач (без hints/эталонов) + прогресс по каждой |
| `GET /api/problems/<slug>` | условие, текущий код из `problems/…`, число подсказок, прогресс |
| `PUT /api/problems/<slug>/code` | автосохранение кода в файл |
| `POST /api/problems/<slug>/run` | сохранить код, прогнать, обновить прогресс; ответ: `{status: ok/fail/tle/crash, total, passed, fails[{n, desc, expected, got, error}], stdout, elapsed, solve_time}` |
| `POST /api/problems/<slug>/reset` | бэкап в `.attempts/<slug>_<timestamp>.py`, восстановить шаблон |
| `GET /api/problems/<slug>/hints/<n>` | n-я подсказка (счётчик открытых — в прогресс) |
| `GET /api/problems/<slug>/solution` | эталон (отметить в прогрессе `peeked`) |
| `POST /api/problems/<slug>/timer` | `{action: start/stop}` |

Slug валидировать по meta (никаких путей из запроса). `.progress.json`:
`{slug: {status, attempts, solves, solved_at, last_run, started_at, best_time, hints, peeked}}`.

### 5.4 Интерфейс

Один экран, три зоны, светлая и тёмная тема (переключатель, по умолчанию системная).

- **Сайдбар** — прогресс-бар `N/75`; задачи сгруппированы по 12 темам (сворачиваемые, счётчик `2/8`);
  у каждой статус (решена / пробовал / не начата), номер, название, цветная метка сложности.
  Поиск по названию, фильтры: статус, сложность. Кнопки «Следующая нерешённая» и «Случайная».
- **Панель задачи** (слева от редактора) — вкладки:
  «Условие» (название, сложность, ссылка на LeetCode, текст с моноширинными примерами);
  «Подсказки» (открываются по одной по клику);
  «Решение» (эталон скрыт за кнопкой с подтверждением; подсветка кода).
- **Редактор** — CodeMirror: Python, отступ 4 пробела, Tab = отступ, нумерация строк, автосохранение (debounce ~1 c).
  Над ним: «Запустить» (`Ctrl+Enter`), «Сбросить» (с подтверждением), таймер (старт/стоп, показывает mm:ss;
  при успешном прогоне фиксируется время решения).
- **Результаты** (под редактором) — итог `5/7 тестов пройдено · 0.03 c`, статус цветом; по каждому провалу:
  описание кейса, «ожидалось» / «получено» или traceback; отдельным блоком stdout. TLE и crash — понятным текстом.
- **Главная** (когда задача не выбрана) — прогресс по темам и сложности, список «Пора повторить»
  (5 давно решённых, «N дней назад»), лучшее/среднее время.

Навигация через hash (`#/two_sum`), чтобы работали обновление страницы и «назад». Вёрстка под десктоп,
ширина панелей регулируется перетаскиванием. Состояние (выбранная задача, тема, ширины) — в `localStorage`,
всё существенное (код, прогресс) — только на сервере.

## 6. Задачи (порядок = id 1..75)

URL: `https://leetcode.com/problems/<lc-slug>/`. В каждой задаче 2 подсказки: первая наводящая, вторая — почти идея решения.
Эталон: оптимальное решение, первой строкой комментарий со сложностью по времени и памяти.

Perf-кейсы (помечены ⏱) должны валить наивное решение по таймауту, но проходить на эталоне за доли секунды.

### 01_arrays_hashing — «Массивы и хеширование»
| slug | LeetCode | Сигнатура | Тесты |
|---|---|---|---|
| contains_duplicate | contains-duplicate (E) | `contains_duplicate(nums) -> bool` | |
| valid_anagram | valid-anagram (E) | `is_anagram(s, t) -> bool` | |
| two_sum | two-sum (E) | `two_sum(nums, target) -> List[int]` | norm=sorted |
| group_anagrams | group-anagrams (M) | `group_anagrams(strs) -> List[List[str]]` | norm=srt2 |
| top_k_frequent | top-k-frequent-elements (M) | `top_k_frequent(nums, k)` | norm=sorted, ответ однозначен |
| product_except_self | product-of-array-except-self (M) | `product_except_self(nums)` | нули: один и два |
| encode_decode_strings | encode-and-decode-strings (M) | `class Codec: encode(strs) -> str; decode(s) -> List[str]` | round-trip на новом экземпляре; `[]`, `[""]`, `["",""]`, строки с `#`, `,`, цифрами, юникодом; encode обязан вернуть str |
| longest_consecutive | longest-consecutive-sequence (M) | `longest_consecutive(nums) -> int` | ⏱ `list(range(100000,0,-1))` → 100000 |

### 02_two_pointers — «Два указателя»
| valid_palindrome | valid-palindrome (E) | `is_palindrome(s) -> bool` | `"0P"`, `" "` |
|---|---|---|---|
| three_sum | 3sum (M) | `three_sum(nums) -> List[List[int]]` | norm=srt2; `[0,0,0,0]` |
| container_with_most_water | container-with-most-water (M) | `max_area(height) -> int` | ⏱ `list(range(1,50001))` → 625000000 |

### 03_sliding_window — «Скользящее окно»
| best_time_to_buy_sell_stock | best-time-to-buy-and-sell-stock (E) | `max_profit(prices) -> int` | |
|---|---|---|---|
| longest_substring_without_repeating | longest-substring-without-repeating-characters (M) | `length_of_longest_substring(s) -> int` | `"abba"`, `"dvdf"` |
| longest_repeating_character_replacement | longest-repeating-character-replacement (M) | `character_replacement(s, k) -> int` | |
| minimum_window_substring | minimum-window-substring (H) | `min_window(s, t) -> str` | `("a","aa")→""`, `("bba","ab")→"ba"` |

### 04_stack_binary_search — «Стек и бинарный поиск»
| valid_parentheses | valid-parentheses (E) | `is_valid(s) -> bool` | `"]"`, `"(("` |
|---|---|---|---|
| find_min_rotated | find-minimum-in-rotated-sorted-array (M) | `find_min(nums) -> int` | не повёрнутый, длина 1 и 2 |
| search_rotated | search-in-rotated-sorted-array (M) | `search(nums, target) -> int` | `([3,1],1)→1`, `([5,1,3],5)→0` |

### 05_linked_list — «Связные списки»
Все через `build_list` / `to_list` и `t.eq`.
| reverse_linked_list | reverse-linked-list (E) | `reverse_list(head)` | |
|---|---|---|---|
| linked_list_cycle | linked-list-cycle (E) | `has_cycle(head) -> bool` | `build_list(vals, pos)`; `([1],0)` → True |
| merge_two_sorted_lists | merge-two-sorted-lists (E) | `merge_two_lists(list1, list2)` | |
| merge_k_sorted_lists | merge-k-sorted-lists (H) | `merge_k_lists(lists)` | `[]`, `[[]]`, `[[],[1],[]]` |
| remove_nth_from_end | remove-nth-node-from-end-of-list (M) | `remove_nth_from_end(head, n)` | удаление головы |
| reorder_list | reorder-list (M) | `reorder_list(head) -> None` | in-place, проверять `to_list(head)` после вызова |

### 06_trees — «Деревья»
Все через `build_tree` / `tree_to_list` и `t.eq`.
| invert_binary_tree | invert-binary-tree (E) | `invert_tree(root)` | |
|---|---|---|---|
| max_depth_binary_tree | maximum-depth-of-binary-tree (E) | `max_depth(root) -> int` | |
| same_tree | same-tree (E) | `is_same_tree(p, q) -> bool` | `[1,2]` vs `[1,None,2]` |
| subtree_of_another_tree | subtree-of-another-tree (E) | `is_subtree(root, sub_root) -> bool` | `([12],[2])` → False (ловит наивную сериализацию) |
| lca_of_bst | lowest-common-ancestor-of-a-binary-search-tree (M) | `lowest_common_ancestor(root, p, q)` | p, q — узлы (`find_node`), сравнивать `.val` результата |
| level_order_traversal | binary-tree-level-order-traversal (M) | `level_order(root) -> List[List[int]]` | |
| validate_bst | validate-binary-search-tree (M) | `is_valid_bst(root) -> bool` | `[5,4,6,None,None,3,7]` → False, `[2,2,2]` → False |
| kth_smallest_in_bst | kth-smallest-element-in-a-bst (M) | `kth_smallest(root, k) -> int` | |
| construct_from_preorder_inorder | construct-binary-tree-from-preorder-and-inorder-traversal (M) | `build_tree_pre_in(preorder, inorder)` | имя НЕ `build_tree` — конфликт с lib |
| max_path_sum | binary-tree-maximum-path-sum (H) | `max_path_sum(root) -> int` | `[-3]`, `[-2,-1]` → -1 |
| serialize_deserialize_tree | serialize-and-deserialize-binary-tree (H) | `class Codec: serialize(root) -> str; deserialize(data)` | round-trip, отрицательные и повторяющиеся значения, пустое дерево |

### 07_tries_heap — «Префиксные деревья и кучи»
| implement_trie | implement-trie-prefix-tree (M) | `class Trie: insert, search, starts_with` | |
|---|---|---|---|
| add_and_search_word | design-add-and-search-words-data-structure (M) | `class WordDictionary: add_word, search` | `.` — любая буква; `"."` на пустом словаре |
| word_search_ii | word-search-ii (H) | `find_words(board, words) -> List[str]` | norm=sorted |
| find_median_from_stream | find-median-from-data-stream (H) | `class MedianFinder: add_num, find_median` | ⏱ 50000 `add_num` + `find_median` после каждого, значения `(i*7919) % 10007`, финал сверить с `sorted` |

### 08_backtracking — «Перебор с возвратом»
| combination_sum | combination-sum (M) | `combination_sum(candidates, target)` | norm=srt2 |
|---|---|---|---|
| word_search | word-search (M) | `exist(board, word) -> bool` | `([["a","a"]],"aaa")` → False |

### 09_graphs — «Графы»
| number_of_islands | number-of-islands (M) | `num_islands(grid) -> int` | grid из строк `"1"`/`"0"`; диагональ не соединяет |
|---|---|---|---|
| clone_graph | clone-graph (M) | `clone_graph(node)` | `graph_to_adj(clone) == adj` и ни один узел копии не совпадает по `id` с оригиналом; `[]` → None, `[[]]` |
| pacific_atlantic | pacific-atlantic-water-flow (M) | `pacific_atlantic(heights)` | norm=rows (НЕ srt2 — ломает координаты) |
| course_schedule | course-schedule (M) | `can_finish(num_courses, prerequisites) -> bool` | ⏱ n=60, рёбра `[i,i+1]` и `[i,i+2]` → True (DFS без мемо экспоненциален) |
| graph_valid_tree | graph-valid-tree (M, premium) | `valid_tree(n, edges) -> bool` | `(2,[])` → False; цикл + изолированная вершина |
| connected_components | number-of-connected-components-in-an-undirected-graph (M, premium) | `count_components(n, edges) -> int` | |
| alien_dictionary | alien-dictionary (H, premium) | `alien_order(words) -> str` | ответов может быть несколько → валидатор (все буквы ровно по разу, порядок согласован со словами); `["abc","ab"]` → `""`, `["z","x","z"]` → `""` |

### 10_dp — «Динамическое программирование»
| climbing_stairs | climbing-stairs (E) | `climb_stairs(n) -> int` | ⏱ 45 → 1836311903 |
|---|---|---|---|
| house_robber | house-robber (M) | `rob(nums) -> int` | ⏱ `[1,2]*50` → 100 |
| house_robber_ii | house-robber-ii (M) | `rob(nums) -> int` | длина 1 и 2 |
| longest_palindromic_substring | longest-palindromic-substring (M) | `longest_palindrome(s) -> str` | валидатор: подстрока, палиндром, нужная длина |
| palindromic_substrings | palindromic-substrings (M) | `count_substrings(s) -> int` | |
| decode_ways | decode-ways (M) | `num_decodings(s) -> int` | `"06"`, `"100"`, `"2101"`; ⏱ `"1"*40` → 165580141 |
| coin_change | coin-change (M) | `coin_change(coins, amount) -> int` | `([186,419,83,408],6249)` → 20 (ловит жадность) |
| max_product_subarray | maximum-product-subarray (M) | `max_product(nums) -> int` | `[-2,3,-4]` → 24, `[-2]` |
| word_break | word-break (M) | `word_break(s, word_dict) -> bool` | ⏱ `"a"*40+"b"` со словарём `a..aaaaa` → False |
| longest_increasing_subsequence | longest-increasing-subsequence (M) | `length_of_lis(nums) -> int` | `[7,7,7,7]` → 1 |
| unique_paths | unique-paths (M) | `unique_paths(m, n) -> int` | ⏱ (17,17) → 601080390 |
| longest_common_subsequence | longest-common-subsequence (M) | `longest_common_subsequence(text1, text2) -> int` | ⏱ `("x"*25,"y"*25)` → 0 |

### 11_greedy_intervals — «Жадные алгоритмы и интервалы»
| maximum_subarray | maximum-subarray (M) | `max_sub_array(nums) -> int` | все отрицательные |
|---|---|---|---|
| jump_game | jump-game (M) | `can_jump(nums) -> bool` | ⏱ `list(range(30,-1,-1)) + [0]` → False |
| insert_interval | insert-interval (M) | `insert(intervals, new_interval)` | norm=as_lists; вставка в начало/конец/пустой список |
| merge_intervals | merge-intervals (M) | `merge(intervals)` | norm=rows; несортированный вход |
| non_overlapping_intervals | non-overlapping-intervals (M) | `erase_overlap_intervals(intervals) -> int` | |
| meeting_rooms | meeting-rooms (E, premium) | `can_attend_meetings(intervals) -> bool` | касание `[1,5],[5,8]` → True |
| meeting_rooms_ii | meeting-rooms-ii (M, premium) | `min_meeting_rooms(intervals) -> int` | `[]` → 0 |

### 12_matrix_bits — «Матрицы и биты»
| rotate_image | rotate-image (M) | `rotate(matrix) -> None` | in-place: проверять матрицу после вызова |
|---|---|---|---|
| spiral_matrix | spiral-matrix (M) | `spiral_order(matrix)` | одна строка, один столбец, 3×2 |
| set_matrix_zeroes | set-matrix-zeroes (M) | `set_zeroes(matrix) -> None` | in-place |
| number_of_1_bits | number-of-1-bits (E) | `hamming_weight(n) -> int` | |
| counting_bits | counting-bits (E) | `count_bits(n) -> List[int]` | |
| reverse_bits | reverse-bits (E) | `reverse_bits(n) -> int` | 32 бита |
| missing_number | missing-number (E) | `missing_number(nums) -> int` | |
| sum_of_two_integers | sum-of-two-integers (M) | `get_sum(a, b) -> int` | отрицательные; доп. проверка: в `inspect.getsource` функции (после удаления `->`) нет `+`, `-`, `sum(` |

Итого 8+3+4+3+6+11+4+2+7+12+7+8 = 75.

## 7. CLAUDE.md

Коротко: это тренажёр к собеседованию. Если пользователь просит помочь с задачей — вести себя как интервьюер:
не выдавать решение и не править файл в `problems/`, пока явно не попросят; давать подсказки по возрастанию;
на просьбу о ревью — оценить корректность, сложность, граничные случаи, стиль и что сказал бы интервьюер.
Не открывать `_data/solutions` пользователю без запроса.

## 8. Критерии готовности

1. `python3 algo.py selftest` — все 75 эталонов проходят все тесты, каждый быстрее ~1 c.
2. На нетронутых заглушках прогон падает для всех 75 задач (ни одна не проходит на `pass`) — проверить циклом.
3. Точечно проверить, что ⏱-кейсы реально валят наивное решение (на 2–3 задачах), а бесконечный цикл даёт TLE.
4. Все эндпоинты из §5.3 проверены запросами (curl) на чистом и частично заполненном прогрессе, включая неизвестный slug.
5. UI открыт в браузере и пройден вручную или через headless-браузер: выбор задачи, правка кода, автосохранение
   в файл, запуск с провалом и с успехом, подсказка, эталон, сброс, таймер, фильтры, обе темы; в консоли нет ошибок.
6. Приложение работает без интернета (нет запросов к CDN).
7. `.progress.json` и `.attempts/` после проверок удалить, `problems/` оставить в виде чистых заглушек.
