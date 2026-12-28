"""A second, slow simulator of version 3. It is written only from the text of V3_PLAN.md.

It shares no code with fivevotes/v3.py. It works with plain Python lists, one stock at a time.
If both give the same account value on each day, then the code does what the plan says.
"""


def average_range(high, low, close, t, days=20):
    """The average daily range of the days t-19 to t."""
    total = 0.0
    for k in range(t - days + 1, t + 1):
        biggest = high[k] - low[k]
        for side in (high[k], low[k]):
            biggest = max(biggest, abs(side - close[k - 1]))
        total += biggest
    return total / days


def simulate(prices, votes, rank, sector, months, first, last):
    """prices: name -> dict of the lists open, high, low, close. votes, rank: name -> list."""
    fee = 0.001
    cash, start_of_month, top, value_yesterday = 1.0, 1.0, 1.0, 1.0
    shares, stops = {}, {}
    orders = {"all": [], "some": {}, "buy": []}
    blocked = halved = finished = False
    history = []

    for t in range(first, last + 1):
        # Open, sales.
        for name in orders["all"]:
            cash += shares.pop(name) * prices[name]["open"][t] * (1 - fee)
            del stops[name]
        for name, count in orders["some"].items():
            shares[name] -= count
            cash += count * prices[name]["open"][t] * (1 - fee)

        # Open, buys. The sector value uses the close of yesterday, or the buy value of today.
        bought_today = {}
        for name in orders["buy"]:
            if len(shares) >= 12:
                break
            p = prices[name]
            price = p["open"][t]
            stop = price - 8 * average_range(p["high"], p["low"], p["close"], t - 1)
            if stop < 0:
                stop = 0.0
            # n shares lose n * (price + fee of the buy - stop + fee of the sale) at the stop.
            lost = (price + price * fee) - (stop - stop * fee)
            amount = min(0.01 * value_yesterday / lost * price, 0.10 * value_yesterday)
            if halved:
                amount = amount * 0.5
            used = 0.0
            for other in shares:
                if sector[other] == sector[name]:
                    before = shares[other] * prices[other]["close"][t - 1]
                    used += bought_today.get(other, before)
            amount = min(amount, 0.25 * value_yesterday - used, cash / (1 + fee))
            if amount <= 0.01 * value_yesterday:
                continue
            shares[name], stops[name] = amount / price, stop
            bought_today[name] = amount
            cash -= amount + amount * fee

        # During the day.
        for name in list(shares):
            if prices[name]["low"][t] <= stops[name]:
                fill = min(prices[name]["open"][t], stops[name])
                cash += shares.pop(name) * fill * (1 - fee)
                del stops[name]

        # Close.
        worth = {name: shares[name] * prices[name]["close"][t] for name in shares}
        value = cash
        for amount in worth.values():
            value += amount
        if t > first and months[t] != months[t - 1]:
            start_of_month, blocked = value_yesterday, False
        if value > top:
            top = value
        history.append(value)

        # Limits.
        if value <= 0.95 * start_of_month:
            blocked = True
        halved = value <= 0.90 * top
        if value <= 0.80 * top:
            finished = True

        # Decisions for tomorrow.
        orders = {"all": [], "some": {}, "buy": []}
        for name in shares:
            if finished or votes[name][t] <= 0:
                orders["all"].append(name)
        stay = [name for name in shares if name not in orders["all"]]
        goal = {}
        for name in stay:
            goal[name] = 0.10 * value if worth[name] > 0.12 * value else worth[name]
        for group in {sector[name] for name in stay}:
            names = [name for name in stay if sector[name] == group]
            together = sum(goal[name] for name in names)
            if together > 0.30 * value:
                for name in names:
                    goal[name] = goal[name] * 0.25 * value / together
        for name in stay:
            if goal[name] < worth[name]:
                too_much = (worth[name] - goal[name]) / prices[name]["close"][t]
                orders["some"][name] = too_much
        if not blocked and not finished:
            ready = [name for name in votes if votes[name][t] >= 3 and name not in shares]
            ready.sort(key=lambda name: (votes[name][t], rank[name][t]), reverse=True)
            orders["buy"] = ready
        value_yesterday = value

    for name in shares:
        cash += shares[name] * prices[name]["close"][last] * (1 - fee)
    history[-1] = cash
    return history


def simulate_lab(lab):
    """Run it on the same market as a Lab3."""
    m = lab.market
    names = list(m.close.columns)
    tables = {"open": m.open, "high": m.high, "low": m.low, "close": m.close}
    prices = {n: {k: table[n].tolist() for k, table in tables.items()} for n in names}
    total = lab.votes.sum(axis=0)
    votes = {n: total[:, i].tolist() for i, n in enumerate(names)}
    rank = {n: lab.rank[:, i].tolist() for i, n in enumerate(names)}
    months = [(day.year, day.month) for day in m.close.index]
    first, last = lab.window.start, lab.window.stop - 1
    return simulate(
        prices, votes, rank, dict(zip(names, lab.sectors, strict=True)), months, first, last
    )
