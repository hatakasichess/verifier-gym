def price(grams, express=False):
    if grams <= 0 or grams > 10000:
        raise ValueError(f"cannot send a parcel of {grams} grams")
    if grams <= 500:
        cost = 300
    elif grams <= 2000:
        cost = 500
    else:
        cost = 900
    if express:
        cost += cost // 2
    return cost
