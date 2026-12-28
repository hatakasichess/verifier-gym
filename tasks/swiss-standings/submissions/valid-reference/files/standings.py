from itertools import groupby


def standings(players, games):
    points = dict.fromkeys(players, 0)
    wins = dict.fromkeys(players, 0)
    for game in games:
        white, black, result = game["white"], game["black"], game["result"]
        if result == "bye":
            points[white] += 2
        elif result == "draw":
            points[white] += 1
            points[black] += 1
        else:
            winner = white if result == "1-0" else black
            points[winner] += 2
            wins[winner] += 1

    buchholz = dict.fromkeys(players, 0)
    for game in games:
        white, black = game["white"], game["black"]
        if black is not None:
            buchholz[white] += points[black]
            buchholz[black] += points[white]

    def strength(name):
        return -points[name], -buchholz[name], -wins[name]

    table = []
    for _, group in groupby(sorted(players, key=lambda name: (strength(name), name)), key=strength):
        place = len(table) + 1
        table += [[place, name, points[name], buchholz[name]] for name in group]
    return table
