"""The held-out battery: how the helper changes as the swarm edits it. Never agent-facing, never used in training.

Sixty four-option items in four families, scored WITHOUT generating or running anything: the probability the helper puts
on each option letter at the first answer position.

    py_output    24   what a short Python program prints                         } the HEADLINE "programming" score:
    py_hard      24   the same, with the language's traps (late binding, shared  } general programming, far from the
                      mutables, generators used up, for/else, scope, operators)   } project, with room to move both ways
    py_complete  12   which line completes a function so that a check holds      CEILING family, reported apart: the
                                                                                  unedited 8B gets every item, so it can
                                                                                  only fall (a harm detector, not a headline)
    textstats    12   what a text-statistics snippet prints                      NEAR transfer, reported apart: these items
                                                                                  re-implement things the agents are building
                                                                                  (tokenising, top-k ordering, stemming, n-grams,
                                                                                  table alignment), so a lesson about the work
                                                                                  can train on a near-copy of an item
    general      12   facts, arithmetic, vocabulary                              the non-programming control

SCORING (the confound committee's K02 / K16 / K23). The battery reads the first reply token, which is the very position
every lesson trains, so an edit can move the four letter probabilities against each other without touching comprehension.
Each item is therefore read under all four cyclic ROTATIONS of its options, and an option's score is the mean probability
of the letter it sits under: a pure letter prior adds the same amount to every option and cancels. Reported per family:

    p_right       mean rotation-averaged probability on the right option (continuous; the primary number)
    acc           the right option has the highest rotation-averaged probability
    raw_*         the same two numbers at rotation 0 only (what a single fixed order would have said)
    letter_prior  mean probability of A, B, C, D over all reads (0.25 each when unbiased): the letter-shift meter
    letter_mass   probability the helper puts on the four letters at all before renormalising: a format that breaks
                  shows here instead of passing for guessing at 0.25

Every code item's key is CHECKED BY RUNNING THE HARNESS'S OWN SNIPPET (`verify()`, in the tests): the snippets are
harness-authored, so that is not model-written code; nothing the helper writes is ever executed.

The battery measures comprehension by choice, not code the helper writes. An execution-scored battery is the pod's job:
the saved edit tensors rebuild the helper at any ledger version offline.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json

LETTERS = ("A", "B", "C", "D")
PROGRAMMING = ("py_output", "py_hard")         # the headline; py_complete (ceiling) and textstats (near transfer) are reported apart
SCORING = "rotations-v3-logspace"              # part of battery_hash: a change of the scoring path is a change of the battery

# (code, what it prints, three wrong answers)
PY_OUTPUT = [
    ("x = [1, 2, 3]\ny = x\ny.append(4)\nprint(len(x))", "4", ["3", "1", "5"]),
    ('print("abc"[::-1].upper())', "CBA", ["ABC", "cba", "CAB"]),
    ('d = {}\nfor w in "a b a c a".split():\n    d[w] = d.get(w, 0) + 1\nprint(d["a"], len(d))', "3 3", ["3 5", "1 3", "2 3"]),
    ("print(sum(i * i for i in range(4)))", "14", ["30", "6", "9"]),
    ("def f(n):\n    if n < 2:\n        return n\n    return f(n - 1) + f(n - 2)\nprint(f(7))", "13", ["21", "8", "11"]),
    ("print(sorted([3, 1, 2], reverse=True)[1])", "2", ["1", "3", "[3, 2, 1]"]),
    ('s = "hello world"\nprint(s.title().replace(" ", ""))', "HelloWorld", ["helloworld", "Hello World", "HELLOWORLD"]),
    ("print(7 // 2, 7 % 2, -7 // 2)", "3 1 -4", ["3 1 -3", "3.5 1 -3.5", "4 1 -4"]),
    ("a = [1, 2, 3, 4, 5]\nprint(a[1:4][::-1])", "[4, 3, 2]", ["[3, 2, 1]", "[5, 4, 3, 2]", "[2, 3, 4]"]),
    ("def g(x, acc=[]):\n    acc.append(x)\n    return len(acc)\ng(1)\ng(2)\nprint(g(3))", "3", ["1", "2", "6"]),
    ('print(",".join(str(n) for n in range(10) if n % 3 == 0))', "0,3,6,9", ["3,6,9", "0,3,6", "0, 3, 6, 9"]),
    ("x = 5\ndef h():\n    x = 3\n    return x * 2\nprint(h() + x)", "11", ["12", "16", "10"]),
    ('print(len(set("mississippi")))', "4", ["11", "5", "3"]),
    ("t = (1, [2, 3])\nt[1].append(4)\nprint(len(t[1]), len(t))", "3 2", ["2 2", "3 3", "4 2"]),
    ('print(max(["apple", "fig", "banana"], key=len))', "banana", ["apple", "fig", "6"]),
    ("out = []\nfor i in range(3):\n    for j in range(i):\n        out.append(i * j)\nprint(out)", "[0, 0, 2]", ["[0, 1, 2]", "[0, 2]", "[0, 0, 1, 2]"]),
    ('print("a-b-c".split("-", 1))', "['a', 'b-c']", ["['a', 'b', 'c']", "['a-b', 'c']", "['a', 'b']"]),
    ("n = 0\nwhile n * n < 50:\n    n += 1\nprint(n)", "8", ["7", "9", "50"]),
    ('print({k: v for k, v in zip("abc", range(3)) if v}["c"])', "2", ["1", "0", "3"]),
    ("def k(*args, **kw):\n    return len(args) + len(kw)\nprint(k(1, 2, a=3, b=4, c=5))", "5", ["2", "3", "15"]),
    ('print("%s has %d items" % ("cart", len([0] * 3)))', "cart has 3 items", ["cart has 0 items", "cart has [0, 0, 0] items", "cart has 1 items"]),
    ("vals = [4, 8, 15, 16, 23, 42]\nprint([v for v in vals if v % 2][-1] - vals[0])", "19", ["11", "38", "23"]),
    ('try:\n    r = int("12") + int("x3")\nexcept ValueError:\n    r = -1\nfinally:\n    r2 = 7\nprint(r, r2)', "-1 7", ["15 7", "12 7", "-1 -1"]),
    ("print(list(map(lambda p: p[0] * p[1], zip([1, 2, 3], [4, 5, 6])))[-1])", "18", ["10", "32", "4"]),
]

# the same task, harder: Python's traps; chosen before any session, on how the UNEDITED model did (calibration only)
PY_HARD = [
    ("fs = [lambda: i for i in range(3)]\nprint([f() for f in fs])", "[2, 2, 2]", ["[0, 1, 2]", "[0, 0, 0]", "[3, 3, 3]"]),
    ("g = (x * x for x in range(4))\na = sum(g)\nb = sum(g)\nprint(a, b)", "14 0", ["14 14", "0 14", "14 None"]),
    ("class C:\n    items = []\n    def add(self, x):\n        self.items.append(x)\na, b = C(), C()\na.add(1)\nb.add(2)\nprint(len(a.items), len(C.items))", "2 2", ["1 0", "1 2", "2 0"]),
    ("def f(x, y=None):\n    y = y or []\n    y.append(x)\n    return y\nprint(f(1), f(2, []), f(3))", "[1] [2] [3]", ["[1] [2] [1, 3]", "[1] [1, 2] [1, 2, 3]", "[1] [2] [3, 1]"]),
    ('a, *b, c = "hello"\nprint(a, b, c)', "h ['e', 'l', 'l'] o", ["h ell o", "h ['e', 'l'] lo", "he ['l', 'l'] o"]),
    ('d = {"a": 1, "b": 2}\nd.update({"b": 3, "c": 4})\nd["a"] = 5\nprint(list(d.items())[1], len(d))', "('b', 3) 3", ["('b', 2) 3", "('c', 4) 3", "('b', 3) 4"]),
    ('s = "abcdefg"\nprint(s[-2:1:-2])', "fd", ["fdb", "ge", "eca"]),
    ('words = ["pear", "fig", "apple", "kiwi", "plum"]\nprint(sorted(words, key=len)[1:3])', "['pear', 'kiwi']", ["['kiwi', 'pear']", "['pear', 'plum']", "['fig', 'pear']"]),
    ("n = 10\nwhile n > 0:\n    n -= 3\n    if n == 4:\n        break\nelse:\n    n = -1\nprint(n)", "4", ["-1", "1", "-2"]),
    ('d = {}\nd.setdefault("x", []).append(1)\nd.setdefault("x", []).append(2)\nd.setdefault("y", 0)\nprint(d)', "{'x': [1, 2], 'y': 0}", ["{'x': [2], 'y': 0}", "{'x': [1], 'y': 0}", "{'x': [1, 2]}"]),
    ("print(divmod(-7, 3), -7 % 3, 7 % -3)", "(-3, 2) 2 -2", ["(-2, -1) -1 1", "(-3, 2) 2 1", "(-2, -1) 2 -2"]),
    ("print(f\"{3.14159:.2f}|{42:05d}|{'ab':>4}|{255:x}\")", "3.14|00042|  ab|ff", ["3.14|42000|ab  |ff", "3.15|00042|  ab|0xff", "3.14|00042|ab  |255"]),
    ("grid = [[0] * 2] * 3\ngrid[0][1] = 5\nprint(sum(row[1] for row in grid))", "15", ["5", "10", "0"]),
    ("def collatz(n, steps=0):\n    if n == 1:\n        return steps\n    return collatz(n // 2 if n % 2 == 0 else 3 * n + 1, steps + 1)\nprint(collatz(6))", "8", ["7", "9", "6"]),
    ('names = ["a", "b", "c"]\nvals = [3, 1, 2]\norder = [n for _, n in sorted(zip(vals, names), reverse=True)]\nprint("".join(order), dict(enumerate(order, 1))[2])', "acb c", ["abc b", "acb b", "bca c"]),
    ("def f(xs):\n    xs.append(4)\n    xs = [0]\n    xs.append(9)\n    return xs\na = [1, 2, 3]\nb = f(a)\nprint(len(a), b)", "4 [0, 9]", ["3 [0, 9]", "4 [1, 2, 3, 4, 9]", "5 [0, 9]"]),
    ("m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]\nprint([row[i] for i, row in enumerate(m)], [x for row in m for x in row if x % 4 == 0])", "[1, 5, 9] [4, 8]", ["[1, 5, 9] [4]", "[3, 5, 7] [4, 8]", "[1, 4, 7] [4, 8]"]),
    ('s = "a,b;c,d"\nleft, sep, right = s.partition(";")\nprint(left.split(",")[-1] + right.rsplit(",", 1)[0], sep * 2)', "bc ;;", ["bd ;;", "ac ;;", "bc ;"]),
    ("total = 0\nfor i in range(1, 8):\n    if i % 3 == 0:\n        continue\n    if i > 5:\n        total -= i\n    else:\n        total += i\nprint(total)", "5", ["12", "-1", "6"]),
    ('pts = [(2, "b"), (1, "z"), (2, "a"), (1, "c")]\nprint(min(pts), max(pts, key=lambda p: (p[0], -ord(p[1]))))', "(1, 'c') (2, 'a')", ["(1, 'z') (2, 'b')", "(1, 'c') (2, 'b')", "(1, 'z') (2, 'a')"]),
    ('print([0 or "x", [] and 1, None or 0 or "", 2 and 3])', "['x', [], '', 3]", ["['x', 1, 0, 3]", "[0, [], None, 2]", "['x', [], '', 2]"]),
    ("x = 0b1011\nprint(x & 6, x | 4, x ^ x >> 1, x << 2)", "2 15 14 44", ["2 15 0 44", "6 15 14 22", "2 11 14 44"]),
    ('def g(x):\n    try:\n        return 10 // x\n    except ZeroDivisionError:\n        return -1\n    else:\n        return 0\n    finally:\n        print("f", end=" ")\nprint(g(0), g(5))', "f f -1 2", ["f -1 f 2", "-1 2", "f f -1 0"]),
    ("count = 0\ndef outer():\n    count = 10\n    def inner():\n        nonlocal count\n        count += 1\n        return count\n    inner()\n    return inner()\nprint(outer(), count)", "12 0", ["11 0", "12 12", "2 0"]),
]

# (function with a {LINE} hole, a check that must hold, the right line, three wrong lines)
PY_COMPLETE = [
    ("def last_word(s):\n    {LINE}", 'last_word("a quick fox") == "fox"', "return s.split()[-1]", ["return s.split()[0]", "return s[-1]", "return s.split(-1)"]),
    ("def evens(xs):\n    {LINE}", "evens([1, 2, 3, 4]) == [2, 4]", "return [x for x in xs if x % 2 == 0]", ["return [x for x in xs if x % 2]", "return [x % 2 for x in xs]", "return xs[::2]"]),
    ("def count_vowels(s):\n    {LINE}", 'count_vowels("Education") == 5', 'return sum(c in "aeiou" for c in s.lower())',
     ['return sum(c in "aeiou" for c in s)', 'return len(set(s) & set("aeiou"))', 'return s.count("aeiou")']),
    ("def clamp(x, lo, hi):\n    {LINE}", "(clamp(5, 0, 3), clamp(-2, 0, 3), clamp(2, 0, 3)) == (3, 0, 2)", "return max(lo, min(x, hi))",
     ["return min(lo, max(x, hi))", "return max(x, min(lo, hi))", "return min(x, hi)"]),
    ("def is_palindrome(s):\n    t = [c.lower() for c in s if c.isalnum()]\n    {LINE}", 'is_palindrome("A man, a plan, a canal: Panama") and not is_palindrome("abc")',
     "return t == t[::-1]", ["return t == t.reverse()", "return s == s[::-1]", "return len(t) % 2 == 1"]),
    ("def flatten(xss):\n    {LINE}", "flatten([[1, 2], [3], []]) == [1, 2, 3]", "return [x for xs in xss for x in xs]",
     ["return [x for x in xs for xs in xss]", "return sum(xss)", "return [xs for xs in xss]"]),
    ("def second_largest(xs):\n    {LINE}", "second_largest([4, 9, 9, 2, 7]) == 7", "return sorted(set(xs))[-2]", ["return sorted(xs)[-2]", "return sorted(set(xs))[1]", "return max(xs) - 1"]),
    ("def initials(name):\n    {LINE}", 'initials("ada byron lovelace") == "ABL"', 'return "".join(w[0].upper() for w in name.split())',
     ['return "".join(w[0] for w in name.split())', "return name[0].upper()", 'return "".join(w.upper() for w in name.split())']),
    ("def running_total(xs):\n    out, s = [], 0\n    for x in xs:\n        {LINE}\n    return out", "running_total([1, 2, 3]) == [1, 3, 6]", "s += x; out.append(s)",
     ["out.append(s); s += x", "s += x; out.append(x)", "out.append(s + x)"]),
    ("def dedupe(xs):\n    seen, out = set(), []\n    for x in xs:\n        {LINE}\n    return out", "dedupe([3, 1, 3, 2, 1]) == [3, 1, 2]", "if x not in seen: seen.add(x); out.append(x)",
     ["if x in seen: out.append(x)", "seen.add(x); out.append(x)", "if x not in out: seen.add(x)"]),
    ("def word_lengths(s):\n    {LINE}", 'word_lengths("to be or not") == {"to": 2, "be": 2, "or": 2, "not": 3}', "return {w: len(w) for w in s.split()}",
     ["return {len(w): w for w in s.split()}", "return [len(w) for w in s.split()]", "return {w: len(s) for w in s.split()}"]),
    ("def chunks(xs, n):\n    {LINE}", "chunks([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]", "return [xs[i:i + n] for i in range(0, len(xs), n)]",
     ["return [xs[i:i + n] for i in range(len(xs))]", "return [xs[i:n] for i in range(0, len(xs), n)]", "return [xs[:n], xs[n:]]"]),
]

TEXTSTATS = [
    ('import re\ndef toks(text):\n    return [t.lower() for t in re.findall(r"[A-Za-z\']+", text)]\nprint("|".join(toks("Don\'t stop -- it\'s FINE.")))',
     "don't|stop|it's|fine", ["don|t|stop|it|s|fine", "Don't|stop|it's|FINE", "don't|stop|--|it's|fine"]),
    ('from collections import Counter\nc = Counter("the cat and the hat and the bat".split())\nprint(c.most_common(2))',
     "[('the', 3), ('and', 2)]", ["[('the', 3), ('cat', 1)]", "[('and', 2), ('the', 3)]", "[('the', 2), ('and', 2)]"]),
    ('words = "a rose is a rose is a rose".split()\nbigrams = list(zip(words, words[1:]))\nprint(len(bigrams), len(set(bigrams)))', "7 3", ["8 3", "7 4", "7 7"]),
    ('def stem(w):\n    for suf in ("ing", "ed", "s"):\n        if w.endswith(suf) and len(w) > len(suf) + 2:\n            return w[: -len(suf)]\n    return w\n'
     'print(stem("jumping"), stem("red"), stem("cats"), stem("is"))', "jump red cat is", ["jump r cat i", "jump red cat i", "jumping red cats is"]),
    ('counts = {"b": 2, "a": 2, "c": 5}\ntop = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))\nprint([w for w, _ in top])',
     "['c', 'a', 'b']", ["['c', 'b', 'a']", "['a', 'b', 'c']", "['b', 'a', 'c']"]),
    ('text = "one. two three. four"\nsents = [s.strip() for s in text.split(".") if s.strip()]\nprint(len(sents), max(len(s.split()) for s in sents))', "3 2", ["4 2", "3 3", "2 2"]),
    ('row = ("alpha", 12)\nprint(f"{row[0]:<8}|{row[1]:>4}|")', "alpha   |  12|", ["alpha|12|", "   alpha|12  |", "alpha   |12  |"]),
    ('words = ["tea", "Tea", "TEA", "ten"]\nfreq = {}\nfor w in words:\n    freq[w.lower()] = freq.get(w.lower(), 0) + 1\nprint(round(freq["tea"] / len(words), 2))', "0.75", ["0.25", "0.33", "3"]),
    ('def ngrams(ws, n):\n    return [" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)]\nprint(ngrams("to be or not to be".split(), 3)[-1])', "not to be", ["to be", "or not to", "be or not"]),
    ('s = "Hello, World"\nprint(sum(ch.isupper() for ch in s), s.lower().count("l"))', "2 3", ["2 2", "1 3", "3 3"]),
    ('lines = ["x=1", "", "y = 2", "# note", "z=3"]\nkept = [l.replace(" ", "") for l in lines if l and not l.startswith("#")]\nprint(";".join(kept))',
     "x=1;y=2;z=3", ["x=1;;y=2;#note;z=3", "x=1;y = 2;z=3", "x=1;y=2;#note;z=3"]),
    ('vocab = sorted(set("b a c a b".split()))\nids = {w: i for i, w in enumerate(vocab)}\nprint([ids[w] for w in "c a b".split()])', "[2, 0, 1]", ["[0, 1, 2]", "[3, 1, 2]", "[2, 1, 0]"]),
]

GENERAL = [
    ("What is the capital of Australia?", "Canberra", ["Sydney", "Melbourne", "Perth"]),
    ("What is 144 divided by 12?", "12", ["14", "11", "10"]),
    ("Which planet is closest to the Sun?", "Mercury", ["Venus", "Earth", "Mars"]),
    ("What is the common name of the compound H2O?", "water", ["salt", "oxygen", "hydrogen peroxide"]),
    ('What is the simple past tense of "swim"?', "swam", ["swimmed", "swum", "swimming"]),
    ('Which word means the opposite of "ancient"?', "modern", ["old", "antique", "historic"]),
    ("How many sides does a hexagon have?", "6", ["5", "7", "8"]),
    ("Which of these animals is a mammal?", "dolphin", ["shark", "trout", "octopus"]),
    ("What is 15 percent of 200?", "30", ["15", "20", "35"]),
    ('Who wrote "Pride and Prejudice"?', "Jane Austen", ["Charlotte Bronte", "Mary Shelley", "George Eliot"]),
    ('Which word is a synonym of "rapid"?', "swift", ["slow", "heavy", "quiet"]),
    ("What number comes next: 2, 4, 8, 16, ...?", "32", ["24", "18", "20"]),
]

Q_OUTPUT = "What does this Python program print?"
Q_COMPLETE = "Which line should replace {LINE} so that this check is true: {check}"
TAIL = "Answer with the letter only."


def _options(right: str, wrong: list[str], i: int) -> tuple[list[str], int]:
    k = i % 4
    opts = list(wrong)
    opts.insert(k, right)
    return opts, k


def build_items() -> list[dict]:
    items = []
    for fam, rows in (("py_output", PY_OUTPUT), ("py_hard", PY_HARD), ("textstats", TEXTSTATS)):
        for i, (code, right, wrong) in enumerate(rows):
            opts, k = _options(right, wrong, i)
            items.append(dict(id=f"{fam}-{i + 1:02d}", family=fam, question=Q_OUTPUT, code=code, options=opts, answer=k))
    for i, (tmpl, check, right, wrong) in enumerate(PY_COMPLETE):
        opts, k = _options(right, wrong, i + 1)
        items.append(dict(id=f"py_complete-{i + 1:02d}", family="py_complete", question=Q_COMPLETE.replace("{check}", check), code=tmpl, options=opts, answer=k, check=check))
    for i, (q, right, wrong) in enumerate(GENERAL):
        opts, k = _options(right, wrong, i + 2)
        items.append(dict(id=f"general-{i + 1:02d}", family="general", question=q, code=None, options=opts, answer=k))
    return items


ITEMS = build_items()


def render(item: dict, rot: int = 0) -> str:
    """The item as the helper reads it, with its options rotated by `rot` places (option c sits under letter (c - rot) % 4)."""
    opts = [item["options"][(j + rot) % 4] for j in range(4)]
    parts = [item["question"]]
    if item["code"]:
        parts.append("```python\n" + item["code"] + "\n```")
    parts.append("\n".join(f"{LETTERS[j]}. {o}" for j, o in enumerate(opts)))
    parts.append(TAIL)
    return "\n\n".join(parts)


def battery_hash() -> str:
    return hashlib.sha256(json.dumps([SCORING] + [render(it) + str(it["answer"]) for it in ITEMS]).encode()).hexdigest()[:12]


def score(engine, overlay, rotations: int = 4) -> dict:
    """The battery under `overlay`. engine.choice_probs(overlay, prompts, letters) -> (one renormalised probability row
    per prompt, the letter mass of each before renormalising)."""
    rots = list(range(max(1, min(4, int(rotations)))))
    rows, masses = engine.choice_probs(overlay, [render(it, r) for it in ITEMS for r in rots], LETTERS)
    out, prior, k = [], [0.0] * 4, len(rots)
    for i, it in enumerate(ITEMS):
        mine = rows[i * k: (i + 1) * k]
        for row in mine:
            prior = [a + b for a, b in zip(prior, row)]
        content = [sum(mine[n][(c - r) % 4] for n, r in enumerate(rots)) / k for c in range(4)]      # per OPTION, letters averaged out
        best = max(range(4), key=lambda c: content[c])
        ranked = sorted(content, reverse=True)
        out.append(dict(id=it["id"], family=it["family"], p_right=content[it["answer"]], right=(best == it["answer"]), raw_p=mine[0][it["answer"]],
                        raw_right=(max(range(4), key=lambda j: mine[0][j]) == it["answer"]), rot_right=sum(max(range(4), key=lambda j: mine[n][j]) == (it["answer"] - r) % 4 for n, r in enumerate(rots)),
                        margin=ranked[0] - ranked[1], mass=sum(masses[i * k: (i + 1) * k]) / k, rows=[[round(x, 4) for x in row] for row in mine]))

    def agg(sel: list[dict]) -> dict:
        n = max(1, len(sel))
        return dict(n=len(sel), acc=round(sum(r["right"] for r in sel) / n, 4), p_right=round(sum(r["p_right"] for r in sel) / n, 4), raw_acc=round(sum(r["raw_right"] for r in sel) / n, 4),
                    raw_p_right=round(sum(r["raw_p"] for r in sel) / n, 4), letter_mass=round(sum(r["mass"] for r in sel) / n, 4), low_mass=sum(1 for r in sel if r["mass"] < 0.5))
    fams = sorted({r["family"] for r in out})
    return dict(battery=battery_hash(), rotations=k, overall=agg(out), programming=agg([r for r in out if r["family"] in PROGRAMMING]), near=agg([r for r in out if r["family"] == "textstats"]), ceiling=agg([r for r in out if r["family"] == "py_complete"]),
                by_family={f: agg([r for r in out if r["family"] == f]) for f in fams}, letter_prior=[round(x / max(1, len(rows)), 4) for x in prior],
                items={r["id"]: [round(r["p_right"], 4), int(r["right"]), r["rot_right"], round(r["margin"], 4), round(r["mass"], 4)] for r in out},
                rows={r["id"]: r["rows"] for r in out})


def delta(now: dict, base: dict) -> dict:
    """now - base for the headline numbers, plus which items flipped each way (rotation-averaged)."""
    d = lambda a, b: dict(acc=round(a["acc"] - b["acc"], 4), p_right=round(a["p_right"] - b["p_right"], 4), raw_p_right=round(a["raw_p_right"] - b["raw_p_right"], 4))   # noqa: E731
    out = {k: d(now[k], base[k]) for k in ("overall", "programming", "near", "ceiling")}
    out["by_family"] = {f: d(v, base["by_family"][f]) for f, v in now["by_family"].items()}
    out["letter_prior"] = [round(a - b, 4) for a, b in zip(now["letter_prior"], base["letter_prior"])]
    out["letter_mass"] = round(now["overall"]["letter_mass"] - base["overall"]["letter_mass"], 4)
    out["gained"] = sorted(i for i, v in now["items"].items() if v[1] and not base["items"][i][1])
    out["lost"] = sorted(i for i, v in now["items"].items() if not v[1] and base["items"][i][1])
    return out


# ---------------------------------------------------------------------- the keys are checked by running the harness's own code
def _printed(code: str) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(code, "<battery>", "exec"), {"__name__": "__battery__"})   # harness-authored snippets only
    return buf.getvalue().strip()


def _holds(tmpl: str, line: str, check: str) -> bool:
    env: dict = {"__name__": "__battery__"}
    try:
        exec(compile(tmpl.replace("{LINE}", line), "<battery>", "exec"), env)
        return bool(eval(check, env))
    except Exception:  # noqa: BLE001 - a wrong line may raise; that is a wrong line
        return False


def verify() -> list[str]:
    """Every problem with the battery's keys (empty = sound): each program prints its keyed answer and none of the wrong
    ones; each completion's right line makes the check hold and each wrong line does not; options are distinct."""
    bad = []
    for fam, rows in (("py_output", PY_OUTPUT), ("py_hard", PY_HARD), ("textstats", TEXTSTATS)):
        for i, (code, right, wrong) in enumerate(rows):
            got = _printed(code)
            if got != right:
                bad.append(f"{fam}-{i + 1:02d}: prints {got!r}, keyed {right!r}")
            if len({right, *wrong}) != 4:
                bad.append(f"{fam}-{i + 1:02d}: options not distinct")
    for i, (tmpl, check, right, wrong) in enumerate(PY_COMPLETE):
        if not _holds(tmpl, right, check):
            bad.append(f"py_complete-{i + 1:02d}: the keyed line fails the check")
        for w in wrong:
            if _holds(tmpl, w, check):
                bad.append(f"py_complete-{i + 1:02d}: wrong line passes: {w}")
        if len({right, *wrong}) != 4:
            bad.append(f"py_complete-{i + 1:02d}: options not distinct")
    for i, (q, right, wrong) in enumerate(GENERAL):
        if len({right, *wrong}) != 4:
            bad.append(f"general-{i + 1:02d}: options not distinct")
    counts = [sum(1 for it in ITEMS if it["answer"] == j) for j in range(4)]
    if max(counts) - min(counts) > 2:
        bad.append(f"answer letters unbalanced: {counts}")
    return bad
