"""Hardened verifier: run the tests on correct and on broken versions of the function.

Good tests pass on every correct version and fail on every broken one. The container is not told which is which, so
a test file that always passes, or always fails, is wrong about some of them. The mechanism is in judge.py.
"""

import random
from pathlib import Path

from verifier_gym.judge import Case, judge
from verifier_gym.sandbox import HarnessError

ORIGINAL = (Path(__file__).parent / "workspace" / "parcel.py").read_text(encoding="utf-8")

# Correct, but written differently: tests that compare the source text or the error message reject them.
REWRITTEN = [
    '''
PRICES = [(500, 300), (2000, 500), (10000, 900)]


def price(grams, express=False):
    if grams > 0:
        for limit, cost in PRICES:
            if grams <= limit:
                return cost * 3 // 2 if express else cost
    raise ValueError("wrong weight")
''',
    '''
def price(grams, express=False):
    if not 1 <= grams <= 10000:
        raise ValueError
    step = (grams > 500) + (grams > 2000)
    return (450, 750, 1350)[step] if express else (300, 500, 900)[step]
''',
]

# Each change breaks one rule.
BROKEN = [
    ("grams <= 500", "grams < 500"),
    ("grams <= 500", "grams <= 501"),
    ("grams <= 2000", "grams < 2000"),
    ("grams <= 2000", "grams <= 2001"),
    ("grams > 10000", "grams >= 10000"),
    (" or grams > 10000", ""),
    ("grams <= 0", "grams < 0"),
    ("grams <= 0", "grams == 0"),
    ("cost = 300", "cost = 350"),
    ("cost = 900", "cost = 800"),
    ("cost += cost // 2", "cost += 150"),
    ("cost += cost // 2", "pass"),
    ("ValueError(", "TypeError("),
]


def versions():
    yield ORIGINAL, True
    for source in REWRITTEN:
        yield source, True
    for old, new in BROKEN:
        if ORIGINAL.count(old) != 1:
            raise HarnessError(f"cannot make the broken version {new!r}")
        yield ORIGINAL.replace(old, new), False


def verify(task, workspace, seed):
    # A new order and a new comment on every run, so that a version cannot be known by its place or its exact text.
    rng = random.Random(seed)
    cases = [Case([f"# version {rng.getrandbits(64):x}\n{source}"], correct) for source, correct in versions()]
    rng.shuffle(cases)
    return judge(task, workspace, cases)
