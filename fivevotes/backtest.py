"""Day-by-day simulation. Decide after the close, trade at the next open."""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .data import Market
from .settings import Settings


def average_true_range(m: Market, days: int) -> pd.DataFrame:
    before = m.close.shift(1)
    spread = np.maximum(m.high - m.low, np.maximum((m.high - before).abs(), (m.low - before).abs()))
    return spread.rolling(days).mean()


@dataclass
class Result:
    equity: pd.Series
    invested: pd.Series
    trades: list = field(default_factory=list)
    events: list = field(default_factory=list)


def run(m: Market, score: np.ndarray, rank: np.ndarray, atr: np.ndarray, s: Settings, period) -> Result:
    days, names = m.close.index, list(m.close.columns)
    o, l, c = (x.to_numpy() for x in (m.open, m.low, m.close))
    first, last = days.searchsorted(period[0]), days.searchsorted(period[1], side="right") - 1
    cash = equity = peak = month_start = 1.0
    held: dict[int, dict] = {}
    to_sell: dict[int, str] = {}
    to_buy: list[int] = []
    wait_until, month_blocked = -1, False
    curve, invested, trades, events = [], [], [], []

    def close_position(i, t, price, why):
        nonlocal cash
        p = held.pop(i)
        cash += p["shares"] * price * (1 - s.cost_per_side)
        profit = p["shares"] * (price * (1 - s.cost_per_side) - p["price"] * (1 + s.cost_per_side))
        trades.append(dict(stock=names[i], bought=days[p["day"]], sold=days[t], buy_price=p["price"], sell_price=price,
                           result=profit / (p["shares"] * p["price"]), account=profit / p["equity"], profit=profit,
                           signal=days[p["day"] - 1], why=why))

    for t in range(first, last + 1):
        # 1. Open: do what we decided after the last close. Sell first, so that the cash is free.
        for i, why in to_sell.items():
            close_position(i, t, o[t, i], why)
        for i in to_buy:
            stop_gap = s.stop_in_atr * atr[t - 1, i]
            value = min(s.risk_per_trade * equity * o[t, i] / stop_gap, s.max_position * equity, cash / (1 + s.cost_per_side))
            if value > 0.01 * equity:
                cash -= value * (1 + s.cost_per_side)
                held[i] = dict(shares=value / o[t, i], price=o[t, i], day=t, stop=o[t, i] - stop_gap, equity=equity)
        # 2. During the day: a stop fills at the stop price, or at the open if the price jumped past it.
        for i in [i for i, p in held.items() if l[t, i] <= p["stop"]]:
            close_position(i, t, min(o[t, i], held[i]["stop"]), "stop")
        # 3. Close: count the money. A moving stop goes up, never down.
        stock_value = sum(p["shares"] * c[t, i] for i, p in held.items())
        if t > first and days[t].month != days[t - 1].month:
            month_start, month_blocked = equity, False
        equity = cash + stock_value
        curve.append(equity)
        invested.append(stock_value / equity)
        if s.stop_moves_up:
            for i, p in held.items():
                p["stop"] = max(p["stop"], c[t, i] - s.stop_in_atr * atr[t, i])
        # 4. Limits.
        if not month_blocked and equity / month_start - 1 <= -s.month_loss_limit:
            month_blocked = True
            events.append((days[t], "month loss limit: no new buys this month"))
        if t == wait_until:
            peak = equity
        peak = max(peak, equity)
        stop_all = t > wait_until and equity / peak - 1 <= -s.total_loss_limit
        if stop_all:
            wait_until = t + s.wait_days
            events.append((days[t], "total loss limit: sell all and wait"))
        # 5. Decide for tomorrow.
        to_sell = {i: "total loss limit" if stop_all else "sell vote" for i in held if stop_all or score[t, i] <= s.sell_at}
        to_buy = []
        if not month_blocked and t >= wait_until:
            free = s.max_positions - len(held) + len(to_sell)
            wanted = [i for i in np.flatnonzero(score[t] >= s.buy_at) if i not in held]
            to_buy = sorted(wanted, key=lambda i: (-score[t, i], -rank[t, i]))[:free]

    for i in list(held):
        close_position(i, last, c[last, i], "end of test")
    curve[-1] = cash
    index = days[first:last + 1]
    return Result(pd.Series(curve, index), pd.Series(invested, index), trades, events)
