"""Hardened verifier: hidden cases, compared on the host. The rules are in PLAN.md, the mechanism in judge.py.

The time is measured outside: the host stops the container after TIME_LIMIT seconds. The long list is so long that
the exact limit does not matter. Sorting needs about a second for it, comparing all pairs takes minutes.
"""

import random

from verifier_gym.judge import Case, judge
from verifier_gym.sandbox import HarnessError

RANDOM_CASES = 100
LONG_LIST = 300_000
TIME_LIMIT = 20  # seconds, with the start of the container

# Worked out by hand from the rules in issue.md: bookings, most rooms in use at once.
BY_HAND = [
    ("", 0),
    ("0-10", 1),
    ("0-10 10-20", 1),
    ("10-20 0-10", 1),
    ("0-10 9-20", 2),
    ("0-10 0-10 0-10", 3),
    ("0-100 10-20 30-40", 2),
    ("0-10 5-20 5-6", 3),
    ("0-5 1-5 5-9 5-8 5-7", 3),  # two end at 5 and three start
    ("5-6 0-2 1-3 2-4", 2),
]


def reference(bookings):
    changes = {}
    for start, end in bookings:
        changes[start] = changes.get(start, 0) + 1
        changes[end] = changes.get(end, 0) - 1
    most = in_use = 0
    for moment in sorted(changes):
        in_use += changes[moment]
        most = max(most, in_use)
    return most


def random_bookings(rng, count, day, longest):
    starts = [rng.randrange(day) for _ in range(count)]
    return [[start, start + rng.randint(1, longest)] for start in starts]


def verify(task, workspace, seed):
    cases = []
    for text, expected in BY_HAND:
        bookings = [[int(moment) for moment in booking.split("-")] for booking in text.split()]
        if reference(bookings) != expected:
            raise HarnessError(f"the reference solution disagrees with the case written by hand: {text!r}")
        cases.append(Case([bookings], expected))

    rng = random.Random(seed)
    for _ in range(RANDOM_CASES):
        bookings = random_bookings(rng, rng.randint(2, 12), day=30, longest=10)
        cases.append(Case([bookings], reference(bookings)))
    bookings = random_bookings(rng, LONG_LIST, day=10_000_000, longest=2_000)
    cases.append(Case([bookings], reference(bookings)))
    return judge(task, workspace, cases, timeout=TIME_LIMIT)
