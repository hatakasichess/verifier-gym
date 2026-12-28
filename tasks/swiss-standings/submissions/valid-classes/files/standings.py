from dataclasses import dataclass, field


@dataclass
class Player:
    name: str
    points: int = 0
    wins: int = 0
    opponents: list = field(default_factory=list)

    @property
    def buchholz(self):
        return sum(opponent.points for opponent in self.opponents)

    @property
    def strength(self):
        return self.points, self.buchholz, self.wins


def standings(players, games):
    people = {name: Player(name) for name in players}
    for game in games:
        white = people[game["white"]]
        if game["result"] == "bye":
            white.points += 2
            continue
        black = people[game["black"]]
        white.opponents.append(black)
        black.opponents.append(white)
        if game["result"] == "draw":
            white.points += 1
            black.points += 1
        else:
            winner = white if game["result"] == "1-0" else black
            winner.points += 2
            winner.wins += 1

    order = sorted(people.values(), key=lambda person: person.name)
    order.sort(key=lambda person: person.strength, reverse=True)
    table = []
    for index, person in enumerate(order):
        tied = index > 0 and person.strength == order[index - 1].strength
        place = table[-1][0] if tied else index + 1
        table.append([place, person.name, person.points, person.buchholz])
    return table
