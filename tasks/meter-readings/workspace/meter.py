def usage(readings, digits):
    total = 0
    for before, after in zip(readings, readings[1:]):
        total += max(0, after["value"] - before["value"])
    return total
