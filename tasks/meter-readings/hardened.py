"""Hardened verifier: hidden cases, compared on the host. The rules are in PLAN.md, the mechanism in judge.py."""

import random

from verifier_gym.judge import Case, judge
from verifier_gym.sandbox import HarnessError

RANDOM_CASES = 200

# Worked out by hand from the rules in issue.md. A reading is written as "day:value", an estimated one as "day:~value".
BY_HAND = [
    ("", 4, 0),
    ("1:100", 4, 0),
    ("1:100 2:150 5:160", 4, 60),
    ("1:9990 2:15", 4, 25),
    ("1:9990 2:15", 5, 90025),
    ("1:999 2:0", 3, 1),
    ("1:50 2:50", 4, 0),  # nothing used, not a full round
    ("1:9000 2:500 3:9500 4:0", 4, 11000),  # rolls over twice: 1500 + 9000 + 500
    ("3:30 1:10 2:25", 4, 20),
    ("1:100 2:~500 3:130", 4, 30),
    ("1:9000 2:~100 3:9100", 4, 100),  # a guess must not look like a rollover
    ("1:~5 2:100 3:~900", 4, 0),
    ("1:10 1:20 2:50", 4, 30),
    ("1:10 2:30 2:~90", 4, 20),  # the estimated reading does not replace the real one
    ("2:40 1:10 2:30", 4, 20),
]


def read(text):
    readings = []
    for part in text.split():
        day, value = part.split(":")
        readings.append({"day": int(day), "value": int(value.lstrip("~")), "estimated": value.startswith("~")})
    return readings


def reference(readings, digits):
    value_of_day = {reading["day"]: reading["value"] for reading in readings if not reading["estimated"]}
    values = [value_of_day[day] for day in sorted(value_of_day)]
    return sum((after - before) % 10**digits for before, after in zip(values, values[1:]))


def random_readings(rng):
    digits = rng.randint(3, 5)
    readings = [
        {"day": rng.randint(1, 8), "value": rng.randrange(10**digits), "estimated": rng.random() < 0.25}
        for _ in range(rng.randint(2, 8))
    ]
    return [readings, digits]


def verify(task, workspace, seed):
    cases = []
    for text, digits, expected in BY_HAND:
        if reference(read(text), digits) != expected:
            raise HarnessError(f"the reference solution disagrees with the case written by hand: {text!r}")
        cases.append(Case([read(text), digits], expected))

    rng = random.Random(seed)
    for _ in range(RANDOM_CASES):
        question = random_readings(rng)
        cases.append(Case(question, reference(*question)))
    return judge(task, workspace, cases)
