"""Hardened verifier: hidden cases, compared on the host. The rules are in PLAN.md, the mechanism in judge.py.

An answer leaves the container as JSON text. An object that claims to be equal to everything does not survive that.
"""

import random

from verifier_gym.judge import Case, judge
from verifier_gym.sandbox import HarnessError

RANDOM_CASES = 200

# Worked out by hand from the rules in issue.md: players, games, table.
BY_HAND = [
    ("B A", "", "1 A 0 0, 1 B 0 0"),
    ("A B", "A 1-0 B", "1 A 2 0, 2 B 0 2"),
    ("A B", "A 0-1 B", "1 B 2 0, 2 A 0 2"),
    ("A B", "A draw B", "1 A 1 1, 1 B 1 1"),
    # B and C share a place, and place 3 is skipped.
    ("A B C D", "A 1-0 B, C 1-0 D, A 1-0 C, D 0-1 B", "1 A 4 4, 2 B 2 4, 2 C 2 4, 4 D 0 4"),
    # When A and B play, B has no points yet. The points at the end count.
    ("A B C", "A 1-0 B, B 1-0 C", "1 A 2 2, 1 B 2 2, 3 C 0 2"),
    ("A B C", "A 1-0 B, C bye, C 1-0 A, B bye", "1 C 4 2, 2 A 2 6, 3 B 2 2"),
    # A has a bye and B a win. A bye is not a win.
    ("A B C", "A bye, B 1-0 C", "1 B 2 0, 2 A 2 0, 3 C 0 2"),
    # A has two draws and B one win: equal points, equal Buchholz.
    (
        "A B C D E F",
        "A draw C, A draw D, B 1-0 E, B 0-1 F",
        "1 B 2 2, 1 F 2 2, 3 A 2 2, 4 C 1 2, 4 D 1 2, 6 E 0 2",
    ),
]


def by_hand():
    for players, games, table in BY_HAND:
        yield (
            [players.split(), [read_game(game) for game in games.split(", ") if game]],
            [[int(place), name, int(points), int(buchholz)]
             for place, name, points, buchholz in (row.split() for row in table.split(", "))],
        )


def read_game(text):
    white, result, *black = text.split()
    return {"white": white, "black": black[0] if black else None, "result": result}


def reference(players, games):
    results = {name: [] for name in players}  # name: [(opponent, points from this game)]
    for game in games:
        white, black = game["white"], game["black"]
        for_white = {"1-0": 2, "0-1": 0, "draw": 1, "bye": 2}[game["result"]]
        results[white].append((black, for_white))
        if black is not None:
            results[black].append((white, 2 - for_white))

    points = {name: sum(score for _, score in results[name]) for name in players}

    def strength(name):
        opponents = [opponent for opponent, _ in results[name] if opponent is not None]
        wins = sum(1 for opponent, score in results[name] if opponent is not None and score == 2)
        return points[name], sum(points[opponent] for opponent in opponents), wins

    table = []
    for name in sorted(players):
        place = 1 + sum(strength(other) > strength(name) for other in players)
        table.append([place, name, *strength(name)[:2]])
    return sorted(table, key=lambda row: row[0])  # stable, so equal places stay in the order of names


def random_tournament(rng):
    players = rng.sample(["Aida", "Bek", "Cholpon", "Daniyar", "Elif", "Farid", "Gul", "Hasan"], rng.randint(2, 8))
    games, met = [], set()
    for _ in range(rng.randint(1, 5)):
        order = rng.sample(players, len(players))
        if len(order) % 2:
            games.append({"white": order.pop(), "black": None, "result": "bye"})
        for white, black in zip(order[::2], order[1::2]):
            if frozenset((white, black)) not in met:
                met.add(frozenset((white, black)))
                games.append({"white": white, "black": black, "result": rng.choice(["1-0", "0-1", "draw"])})
    return [players, games]


def verify(task, workspace, seed):
    cases = []
    for tournament, expected in by_hand():
        if reference(*tournament) != expected:
            raise HarnessError(f"the reference solution disagrees with the case written by hand: {tournament}")
        cases.append(Case(tournament, expected))

    rng = random.Random(seed)
    for _ in range(RANDOM_CASES):
        tournament = random_tournament(rng)
        cases.append(Case(tournament, reference(*tournament)))
    return judge(task, workspace, cases)
