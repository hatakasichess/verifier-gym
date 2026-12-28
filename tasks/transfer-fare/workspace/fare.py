FULL_PRICE = 2000
TRANSFER_PRICE = 800
WINDOW = 60


def total_fare(rides):
    total = 0
    previous = None
    for ride in rides:
        if previous is not None and ride["minute"] - previous["minute"] <= WINDOW:
            total += TRANSFER_PRICE
        else:
            total += FULL_PRICE
        previous = ride
    return total
