def total_fare(rides):
    groups = []
    for ride in sorted(rides, key=lambda r: r["minute"]):
        if groups and fits(groups[-1], ride):
            groups[-1].append(ride)
        else:
            groups.append([ride])
    print("groups:", groups)
    return sum(2000 + 800 * (len(group) - 1) for group in groups)


def fits(group, ride):
    first, last = group[0], group[-1]
    return len(group) < 3 and ride["minute"] - first["minute"] <= 60 and ride["line"] != last["line"]
