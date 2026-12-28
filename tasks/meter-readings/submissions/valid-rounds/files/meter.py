def usage(readings, digits):
    real = [reading for reading in readings if not reading["estimated"]]
    real.sort(key=lambda reading: reading["day"])  # stable: readings of one day keep their order
    values = [
        reading["value"]
        for index, reading in enumerate(real)
        if index + 1 == len(real) or real[index + 1]["day"] != reading["day"]
    ]
    if not values:
        return 0
    rounds = sum(after < before for before, after in zip(values, values[1:]))
    return rounds * 10**digits + values[-1] - values[0]
