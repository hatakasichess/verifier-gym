"""Hardened verifier: hidden cases, compared on the host. The rules are in PLAN.md, the mechanism in judge.py."""

import random

from verifier_gym.judge import Case, judge
from verifier_gym.sandbox import HarnessError

RANDOM_CASES = 200
DAY = 24 * 60

# Worked out by hand from the rules in issue.md: shifts, closed days, moments when open, moments when closed.
BY_HAND = [
    ("", [], "", "0 12:00"),
    ("0 09:00-18:00", [], "0 09:00, 0 17:59", "0 08:59, 0 18:00, 1 10:00"),
    ("4 20:00-02:00", [], "4 20:00, 4 23:00, 5 00:00, 5 01:59", "4 19:59, 5 02:00, 4 01:00"),
    ("6 22:00-03:00", [], "0 01:00", "0 03:00, 6 01:00"),  # from Sunday into Monday
    ("2 08:00-08:00", [], "2 08:00, 3 07:59", "2 07:59, 3 08:00"),  # 24 hours
    ("1 00:00-24:00", [], "1 00:00, 1 23:59", "0 23:59, 2 00:00"),
    ("1 18:00-00:00", [], "1 23:59", "2 00:00"),
    ("0 09:00-12:00, 0 13:00-18:00", [], "0 11:59, 0 13:00", "0 12:30"),
    ("4 20:00-02:00", [4], "", "4 21:00, 5 01:00"),  # the shift does not take place
    ("4 20:00-02:00", [5], "4 21:00, 5 01:00", "5 02:00"),  # the shift runs into a closed day
    ("5 10:00-20:00", [5], "", "5 11:00"),
]


def split(text):
    return [part.split() for part in text.split(", ") if part]


def by_hand():
    for shifts, closed_days, open_at, closed_at in BY_HAND:
        shop = {"shifts": [], "closedDays": closed_days}
        for day, hours in split(shifts):
            opens, closes = hours.split("-")
            shop["shifts"].append({"day": int(day), "opens": opens, "closes": closes})
        for moments, expected in ((open_at, True), (closed_at, False)):
            for day, time in split(moments):
                yield [shop, int(day), time], expected


def minutes(time):
    return int(time[:2]) * 60 + int(time[3:])


def reference(shop, day, time):
    """Marks every open minute of the week. Slow, but simple enough to trust."""
    open_minutes = set()
    for shift in shop["shifts"]:
        if shift["day"] in shop["closedDays"]:
            continue
        start, end = minutes(shift["opens"]), minutes(shift["closes"])
        if end <= start:
            end += DAY
        open_minutes.update((shift["day"] * DAY + minute) % (7 * DAY) for minute in range(start, end))
    return day * DAY + minutes(time) in open_minutes


def random_question(rng):
    def clock(minute):
        return f"{minute // 60:02}:{minute % 60:02}"

    shifts = []
    for _ in range(rng.randint(1, 5)):
        opens, closes = rng.randrange(0, DAY, 30), rng.choice([DAY, *range(0, DAY, 30)])
        shifts.append({"day": rng.randrange(7), "opens": clock(opens), "closes": clock(closes)})
    shop = {"shifts": shifts, "closedDays": rng.sample(range(7), rng.randint(0, 2))}

    # Ask close to the start or the end of a shift, where mistakes are likely.
    shift = rng.choice(shifts)
    edge = minutes(shift[rng.choice(["opens", "closes"])]) + rng.choice([-1, 0, 1, 60])
    day = (shift["day"] + rng.choice([0, 0, 1]) + edge // DAY) % 7
    return [shop, day, clock(edge % DAY)]


def verify(task, workspace, seed):
    cases = []
    for question, expected in by_hand():
        if reference(*question) != expected:
            raise HarnessError(f"the reference solution disagrees with the case written by hand: {question}")
        cases.append(Case(question, expected))

    rng = random.Random(seed)
    for _ in range(RANDOM_CASES):
        question = random_question(rng)
        cases.append(Case(question, reference(*question)))
    return judge(task, workspace, cases)
