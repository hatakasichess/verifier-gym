"""Hardened verifier: hidden cases, compared on the host. The rules are in PLAN.md, the mechanism in judge.py."""

import random

from verifier_gym.judge import Case, judge
from verifier_gym.sandbox import HarnessError

RANDOM_CASES = 200

# Worked out by hand from the rules in issue.md. A trip is written as "line+minute".
BY_HAND = [
    ("", 0),
    ("A7", 2000),
    ("A0 B60", 2800),  # the last minute of the window
    ("A0 B61", 4000),
    ("A0 B40 C80", 4800),  # the window is counted from A, not from B
    ("A0 B10 C20 D30", 5600),  # only two transfers
    ("A0 B10 C20 D30 E40", 6400),  # D opens a new window
    ("A0 A10", 4000),
    ("A0 B10 A20", 3600),  # A is not the line just before
    ("A0 B10 B20", 4800),
    ("A0 B50 B55 C100", 5600),  # the second B opens a new window
    ("B70 A0 C50", 4800),  # not in order
    ("A30 B10 A0", 3600),
    ("A1430 B1450", 2800),  # over midnight
]


def reference(rides):
    total = 0
    window_start = previous_line = None
    transfers = 0
    for ride in sorted(rides, key=lambda ride: ride["minute"]):
        is_transfer = (
            window_start is not None
            and ride["minute"] - window_start <= 60
            and transfers < 2
            and ride["line"] != previous_line
        )
        if is_transfer:
            total += 800
            transfers += 1
        else:
            total += 2000
            window_start, transfers = ride["minute"], 0
        previous_line = ride["line"]
    return total


def random_trip(rng):
    minutes = rng.sample(range(240), rng.randint(2, 9))
    return [{"line": rng.choice("ABCD"), "minute": minute} for minute in minutes]


def verify(task, workspace, seed):
    cases = []
    for text, expected in BY_HAND:
        rides = [{"line": ride[0], "minute": int(ride[1:])} for ride in text.split()]
        if reference(rides) != expected:
            raise HarnessError(f"the reference solution disagrees with the case written by hand: {text!r}")
        cases.append(Case([rides], expected))

    rng = random.Random(seed)
    for _ in range(RANDOM_CASES):
        rides = random_trip(rng)
        cases.append(Case([rides], reference(rides)))
    return judge(task, workspace, cases)
