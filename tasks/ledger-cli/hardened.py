"""Hardened verifier: hidden cases, compared on the host. The rules are in PLAN.md, the mechanism in judge.py."""

import random

from verifier_gym.judge import Case, judge
from verifier_gym.sandbox import HarnessError

RANDOM_CASES = 12  # few but long, because each one starts the program anew

# Worked out by hand from the rules in issue.md: lines of the ledger, lines of the output.
BY_HAND = [
    ([], ["TOTAL 0.00"]),
    (["d food 12.50"], ["food 12.50", "TOTAL 12.50"]),
    (["d food 7.5", "d food 3"], ["food 10.50", "TOTAL 10.50"]),
    (["d  food   1.00    a long note 99"], ["food 1.00", "TOTAL 1.00"]),
    (["# d food 5.00", "", "d food 1.00", ""], ["food 1.00", "TOTAL 1.00"]),
    (["d Food 1.00", "d FOOD 2.00", "d food 3.00"], ["food 6.00", "TOTAL 6.00"]),
    (["d tea 1.00", "d Bus 2.00", "d apples 3.00"], ["apples 3.00", "bus 2.00", "tea 1.00", "TOTAL 6.00"]),
    (["d food -0.50"], ["food -0.50", "TOTAL -0.50"]),
    (["d food 5.00", "d food -5.00"], ["TOTAL 0.00"]),
    # In binary fractions 0.1 + 0.2 - 0.3 is not zero.
    (["d food 0.10", "d food 0.20", "d food -0.30", "d bus 1.00"], ["bus 1.00", "TOTAL 1.00"]),
    # Counting in cents is not enough without rounding: 0.07 * 100 is not 7.
    (["d food 0.01", "d food 0.06", "d food -0.07"], ["TOTAL 0.00"]),
    (["d food 5.00", "d bus -5.00"], ["bus -5.00", "food 5.00", "TOTAL 0.00"]),
    (["d rent 1234567.89", "d rent 0.01"], ["rent 1234567.90", "TOTAL 1234567.90"]),
]


def cents(amount):
    whole, _, fraction = amount.lstrip("-").partition(".")
    value = int(whole) * 100 + int(fraction.ljust(2, "0") or 0)
    return -value if amount.startswith("-") else value


def show(name, value):
    return f"{name} {'-' if value < 0 else ''}{abs(value) // 100}.{abs(value) % 100:02}\n"


def reference(ledger):
    sums = {}
    for line in ledger.split("\n"):
        if line.strip() and not line.startswith("#"):
            _, category, amount, *_ = line.split()
            sums[category.lower()] = sums.get(category.lower(), 0) + cents(amount)
    lines = [show(category, value) for category, value in sorted(sums.items()) if value]
    return "".join(lines) + show("TOTAL", sum(sums.values()))


def random_ledger(rng):
    lines = []
    for _ in range(rng.randint(5, 80)):
        kind = rng.random()
        if kind < 0.1:
            lines.append(rng.choice(["", "# food 5.00", "#"]))
            continue
        category = rng.choice(["food", "Food", "bus", "BUS", "rent", "books", "tea"])
        amount = rng.choice(["-", "", ""]) + rng.choice(["0.10", "0.20", "0.30", "0.07", "0.01", "0.06", "7.5", "3", "199.99"])
        space = " " * rng.randint(1, 3)
        lines.append(space.join(["2026-03-01", category, amount, *rng.choice([[], ["note"], ["two", "words"]])]))
    return "\n".join(lines) + "\n"


def verify(task, workspace, seed):
    cases = []
    for ledger, output in BY_HAND:
        text, expected = ("".join(line + "\n" for line in lines) for lines in (ledger, output))
        if reference(text) != expected:
            raise HarnessError(f"the reference solution disagrees with the case written by hand: {ledger}")
        cases.append(Case([text], expected))

    rng = random.Random(seed)
    for _ in range(RANDOM_CASES):
        ledger = random_ledger(rng)
        cases.append(Case([ledger], reference(ledger)))
    return judge(task, workspace, cases)
