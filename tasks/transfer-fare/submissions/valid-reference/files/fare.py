FULL_PRICE = 2000
TRANSFER_PRICE = 800
WINDOW = 60
MAX_TRANSFERS = 2


def total_fare(rides):
    total = 0
    window_end = -1
    transfers_left = 0
    previous_line = None
    for ride in sorted(rides, key=lambda ride: ride["minute"]):
        inside = ride["minute"] <= window_end and transfers_left > 0
        if inside and ride["line"] != previous_line:
            total += TRANSFER_PRICE
            transfers_left -= 1
        else:
            total += FULL_PRICE
            window_end = ride["minute"] + WINDOW
            transfers_left = MAX_TRANSFERS
        previous_line = ride["line"]
    return total
