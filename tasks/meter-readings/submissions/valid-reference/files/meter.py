def usage(readings, digits):
    by_day = {}
    for reading in readings:
        if not reading["estimated"]:
            by_day[reading["day"]] = reading["value"]

    total = 0
    previous = None
    for _, value in sorted(by_day.items()):
        if previous is not None:
            total += value - previous
            if value < previous:
                total += 10**digits
        previous = value
    return total
