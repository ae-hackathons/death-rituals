"""Ten classic dynamic-programming problems with tests, for the capability gate (`capability.py`): the "dynamic
programming" reading of the PI's theory, and a task family where a small helper may honestly fall short.

Each task: a name, a terse one-line instruction, a full statement, pytest tests (with one large case that a plain
exponential recursion cannot finish inside the sandbox's time limit), and a harness-authored reference solution.
`verify()` checks that every reference passes its own tests (harness-authored code only; the tests suite runs it).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DPTask:
    name: str
    terse: str
    statement: str
    tests: str
    reference: str


def _t(name: str, terse: str, statement: str, tests: str, reference: str) -> DPTask:
    return DPTask(name, terse, statement.strip(), "from solution import *\n\n" + tests.strip() + "\n", reference.strip() + "\n")


TASKS: list[DPTask] = [
    _t("climb_stairs", "def climb_stairs(n: int) -> int: ways to climb n steps taking 1 or 2 at a time.",
       "Write `def climb_stairs(n: int) -> int`: the number of distinct ways to climb a staircase of n steps when each move climbs 1 or 2 steps. climb_stairs(0) == 1.",
       """
def test_small():
    assert [climb_stairs(n) for n in range(6)] == [1, 1, 2, 3, 5, 8]

def test_large():
    assert climb_stairs(90) == 4660046610375530309
""",
       """
def climb_stairs(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a
"""),
    _t("coin_change", "def coin_change(coins: list[int], amount: int) -> int: fewest coins summing to amount, or -1.",
       "Write `def coin_change(coins: list[int], amount: int) -> int`: the fewest coins (each denomination usable any number of times) whose values sum to amount; -1 if no combination works; 0 for amount 0.",
       """
def test_basic():
    assert coin_change([1, 2, 5], 11) == 3
    assert coin_change([2], 3) == -1
    assert coin_change([1], 0) == 0

def test_greedy_fails():
    assert coin_change([1, 3, 4], 6) == 2

def test_large():
    assert coin_change([7, 11, 13], 9999) == 771
""",
       """
def coin_change(coins, amount):
    inf = float("inf")
    best = [0] + [inf] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and best[a - c] + 1 < best[a]:
                best[a] = best[a - c] + 1
    return -1 if best[amount] == inf else best[amount]
"""),
    _t("lis_length", "def lis_length(nums: list[int]) -> int: length of the longest strictly increasing subsequence.",
       "Write `def lis_length(nums: list[int]) -> int`: the length of the longest strictly increasing subsequence of nums (not necessarily contiguous); 0 for an empty list.",
       """
def test_basic():
    assert lis_length([10, 9, 2, 5, 3, 7, 101, 18]) == 4
    assert lis_length([7, 7, 7]) == 1
    assert lis_length([]) == 0

def test_large():
    nums = [(i * 7919) % 1000 for i in range(3000)]
    assert lis_length(nums) == 100
""",
       """
from bisect import bisect_left

def lis_length(nums):
    tails = []
    for x in nums:
        i = bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)
"""),
    _t("edit_distance", "def edit_distance(a: str, b: str) -> int: Levenshtein distance.",
       "Write `def edit_distance(a: str, b: str) -> int`: the minimum number of single-character insertions, deletions and substitutions that turn a into b.",
       """
def test_basic():
    assert edit_distance("kitten", "sitting") == 3
    assert edit_distance("", "abc") == 3
    assert edit_distance("flaw", "lawn") == 2
    assert edit_distance("same", "same") == 0

def test_large():
    assert edit_distance("ab" * 150, "ba" * 150) == 2
""",
       """
def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]
"""),
    _t("knapsack", "def knapsack(weights: list[int], values: list[int], capacity: int) -> int: best 0/1 knapsack value.",
       "Write `def knapsack(weights: list[int], values: list[int], capacity: int) -> int`: the largest total value of a subset of the items (each used at most once) whose total weight is at most capacity.",
       """
def test_basic():
    assert knapsack([1, 3, 4, 5], [1, 4, 5, 7], 7) == 9
    assert knapsack([5], [10], 4) == 0
    assert knapsack([], [], 10) == 0

def test_large():
    w = [(i * 37) % 23 + 1 for i in range(60)]
    v = [(i * 53) % 31 + 1 for i in range(60)]
    assert knapsack(w, v, 200) == 578
""",
       """
def knapsack(weights, values, capacity):
    best = [0] * (capacity + 1)
    for w, v in zip(weights, values):
        for c in range(capacity, w - 1, -1):
            best[c] = max(best[c], best[c - w] + v)
    return best[capacity]
"""),
    _t("lcs_length", "def lcs_length(a: str, b: str) -> int: length of the longest common subsequence.",
       "Write `def lcs_length(a: str, b: str) -> int`: the length of the longest sequence of characters that appears, in order but not necessarily contiguously, in both a and b.",
       """
def test_basic():
    assert lcs_length("abcde", "ace") == 3
    assert lcs_length("abc", "def") == 0
    assert lcs_length("", "x") == 0

def test_large():
    assert lcs_length("abcd" * 60, "dcba" * 60) == 119
""",
       """
def lcs_length(a, b):
    prev = [0] * (len(b) + 1)
    for ca in a:
        cur = [0]
        for j, cb in enumerate(b, 1):
            cur.append(prev[j - 1] + 1 if ca == cb else max(prev[j], cur[j - 1]))
        prev = cur
    return prev[-1]
"""),
    _t("unique_paths", "def unique_paths(grid: list[list[int]]) -> int: right/down paths from top-left to bottom-right avoiding 1s.",
       "Write `def unique_paths(grid: list[list[int]]) -> int`: the number of paths from the top-left cell to the bottom-right cell moving only right or down, never entering a cell that holds 1 (an obstacle). 0 if either corner is an obstacle.",
       """
def test_basic():
    assert unique_paths([[0, 0, 0], [0, 1, 0], [0, 0, 0]]) == 2
    assert unique_paths([[0, 1], [0, 0]]) == 1
    assert unique_paths([[1]]) == 0

def test_large():
    grid = [[0] * 18 for _ in range(18)]
    assert unique_paths(grid) == 2333606220
""",
       """
def unique_paths(grid):
    if not grid or grid[0][0] or grid[-1][-1]:
        return 0
    cols = len(grid[0])
    row = [0] * cols
    row[0] = 1
    for r in grid:
        for j in range(cols):
            if r[j]:
                row[j] = 0
            elif j:
                row[j] += row[j - 1]
    return row[-1]
"""),
    _t("can_partition", "def can_partition(nums: list[int]) -> bool: can nums split into two equal-sum subsets?",
       "Write `def can_partition(nums: list[int]) -> bool`: whether the list of positive integers can be split into two subsets with equal sums (every number in exactly one subset).",
       """
def test_basic():
    assert can_partition([1, 5, 11, 5]) is True
    assert can_partition([1, 2, 3, 5]) is False
    assert can_partition([2, 2]) is True

def test_large():
    assert can_partition([3] * 50 + [1, 2]) is False
    assert can_partition([97, 89, 83, 79, 73, 71, 67, 61, 59, 53, 47, 43, 41, 37, 31, 29, 23, 19, 17, 13, 11, 7, 5, 3, 2, 2] * 2) is True
""",
       """
def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False
    reach = 1
    for x in nums:
        reach |= reach << x
    return bool(reach >> (total // 2) & 1)
"""),
    _t("word_break", "def word_break(s: str, words: list[str]) -> bool: can s be split into dictionary words?",
       "Write `def word_break(s: str, words: list[str]) -> bool`: whether s can be segmented into a sequence of one or more words from the list (words may be reused). The empty string returns True.",
       """
def test_basic():
    assert word_break("leetcode", ["leet", "code"]) is True
    assert word_break("catsandog", ["cats", "dog", "sand", "and", "cat"]) is False
    assert word_break("", ["a"]) is True

def test_large():
    assert word_break("a" * 120 + "b", ["a", "aa", "aaa", "aaaa"]) is False
""",
       """
def word_break(s, words):
    vocab = set(words)
    ok = [True] + [False] * len(s)
    for i in range(1, len(s) + 1):
        ok[i] = any(ok[j] and s[j:i] in vocab for j in range(i))
    return ok[-1]
"""),
    _t("longest_palindrome_subseq", "def longest_palindrome_subseq(s: str) -> int: length of the longest palindromic subsequence.",
       "Write `def longest_palindrome_subseq(s: str) -> int`: the length of the longest subsequence of s (not necessarily contiguous) that reads the same forwards and backwards; 0 for the empty string.",
       """
def test_basic():
    assert longest_palindrome_subseq("bbbab") == 4
    assert longest_palindrome_subseq("cbbd") == 2
    assert longest_palindrome_subseq("") == 0

def test_large():
    assert longest_palindrome_subseq("abcde" * 40) == 79
""",
       """
def longest_palindrome_subseq(s):
    n = len(s)
    if not n:
        return 0
    dp = [0] * n
    for i in range(n - 1, -1, -1):
        prev, dp[i] = 0, 1
        for j in range(i + 1, n):
            keep = dp[j]
            dp[j] = prev + 2 if s[i] == s[j] else max(dp[j], dp[j - 1])
            prev = keep
    return dp[-1]
"""),
]


def verify() -> list[str]:
    """Every reference passes its own tests (harness-authored code; the expected values were computed, not guessed)."""
    import types
    bad = []
    for t in TASKS:
        mod = types.ModuleType("solution")
        exec(compile(t.reference, f"<{t.name}>", "exec"), mod.__dict__)
        env = dict(mod.__dict__)
        tests = t.tests.replace("from solution import *\n", "")
        exec(compile(tests, f"<{t.name} tests>", "exec"), env)
        for k, fn in list(env.items()):
            if k.startswith("test_") and callable(fn):
                try:
                    fn()
                except AssertionError:
                    bad.append(f"{t.name}.{k}")
    return bad
