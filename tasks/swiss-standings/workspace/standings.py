def standings(players, games):
    points = dict.fromkeys(players, 0)
    buchholz = dict.fromkeys(players, 0)
    wins = dict.fromkeys(players, 0)
    for game in games:
        white, black, result = game["white"], game["black"], game["result"]
        if result in ("1-0", "bye"):
            points[white] += 2
            wins[white] += 1
        elif result == "0-1":
            points[black] += 2
            wins[black] += 1
        else:
            points[white] += 1
            points[black] += 1
        if black is not None:
            buchholz[white] += points[black]
            buchholz[black] += points[white]
    order = sorted(players, key=lambda name: (-points[name], -buchholz[name], -wins[name], name))
    return [[place, name, points[name], buchholz[name]] for place, name in enumerate(order, start=1)]
