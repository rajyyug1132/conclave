"""Version 3: the rules of V3_PLAN.md. The frozen files stay as they are, so this file has its own
simulation. It uses the factors of version 1 from factors.py."""

from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd

from . import factors
from .backtest import Result, average_true_range
from .data import Market
from .settings import PLANNED_ITEMS, Settings

LEVELS = Settings()  # the levels of the five factors, as in version 1


@dataclass(frozen=True)
class Rules:
    buy_at: int = 3
    sell_at: int = 0
    risk: float = 0.01  # loss at the stop with both costs, as a share of the account
    cost: float = 0.001  # for each buy and each sale
    stop_ranges: float = 8.0  # average daily ranges below the buy price
    stocks: int = 12
    smallest: float = 0.01  # skip a buy of this share of the account or less
    stock_buy: float = 0.10  # one stock: at most 10% at a buy ...
    stock_high: float = 0.12  # ... and above 12% at the close, back to 10%
    sector_buy: float = 0.25
    sector_high: float = 0.30
    month_loss: float = 0.05  # no new buys until the end of the month
    half_size_loss: float = 0.10  # below the highest value: new buys are half size
    total_loss: float = 0.20  # below the highest value: sell all and stay out


RULES = Rules()


# ---- Votes ----


def heartbeat(m: Market, first_day: str) -> pd.DataFrame:
    """The filing heartbeat of version 1, with a free first day. There, it is fixed to June 2011."""
    s = LEVELS
    planned = m.filings["items"].str.split(",").map(lambda codes: bool(PLANNED_ITEMS & set(codes)))
    days = pd.date_range(first_day, m.close.index[-1])
    daily = m.filings[~planned].groupby(["date", "ticker"]).size().unstack()
    daily = daily.reindex(index=days, columns=m.close.columns).fillna(0)
    recent = daily.rolling(s.filing_days).sum().shift(1)
    normal = daily.rolling(s.filing_normal_days).mean().shift(1 + s.filing_days) * s.filing_days
    too_many = (recent >= 2) & (recent >= normal + s.filing_size * np.sqrt(normal))
    votes = (recent == 0).astype(int) - too_many.astype(int)
    return votes.where(normal.notna(), 0).reindex(m.close.index).fillna(0).astype(int)


def all_votes(m: Market, first_filing_day: str) -> dict[str, pd.DataFrame]:
    price_factors = (factors.trend, factors.strength, factors.dip, factors.calm)
    votes = {factor.__name__: factor(m, LEVELS) for factor in price_factors}
    return votes | {"heartbeat": heartbeat(m, first_filing_day)}


# ---- Simulation ----


@dataclass
class Position:
    shares: float
    price: float  # the buy price
    day: int  # the day of the buy
    stop: float
    size: float  # the value at the buy
    account: float  # the value of the account when we decided
    profit: float  # so far, after costs
    parts: int = 0  # how often we sold a part


@dataclass
class Account:
    """The money, the stocks that we hold, and the finished trades."""

    cost: float
    cash: float = 1.0
    held: dict[int, Position] = field(default_factory=dict)
    finished: list[tuple] = field(default_factory=list)

    def buy(self, i: int, value: float, price: float, stop: float, day: int, account: float):
        self.cash -= value * (1 + self.cost)
        paid = -value * (1 + self.cost)
        self.held[i] = Position(value / price, price, day, stop, value, account, paid)

    def sell(self, i: int, shares: float, price: float) -> None:
        money = shares * price * (1 - self.cost)
        self.cash += money
        self.held[i].shares -= shares
        self.held[i].profit += money

    def close(self, i: int, price: float, day: int, why: str) -> None:
        self.sell(i, self.held[i].shares, price)
        self.finished.append((i, self.held.pop(i), price, day, why))


def buy_size(price: float, stop: float, account: float, half: bool, r: Rules) -> float:
    """1% risk with both costs, and at most 10% of the account. Half of it after a large loss."""
    loss_of_one_share = price * (1 + r.cost) - stop * (1 - r.cost)
    size = min(r.risk * account / loss_of_one_share * price, r.stock_buy * account)
    return size / 2 if half else size


def smaller_positions(values: dict[int, float], sectors: list, account: float, r: Rules) -> dict:
    """The part of each position that we keep, after the limits for one stock and one sector."""
    keep = {}
    for i, value in values.items():
        too_large = value > r.stock_high * account
        keep[i] = r.stock_buy * account / value if too_large else 1.0
    for sector in {sectors[i] for i in values}:
        members = [i for i in values if sectors[i] == sector]
        total = sum(values[i] * keep[i] for i in members)
        if total > r.sector_high * account:
            for i in members:
                keep[i] *= r.sector_buy * account / total
    return {i: part for i, part in keep.items() if part < 1}


def run(m: Market, votes: np.ndarray, rank: np.ndarray, ranges, sectors: list, r: Rules, period):
    """votes: the total for each day and stock. ranges: the average daily range."""
    days = m.close.index
    open_, low, close = (table.to_numpy() for table in (m.open, m.low, m.close))
    first, last = days.searchsorted(period[0]), days.searchsorted(period[1], side="right") - 1
    a = Account(r.cost)
    account = highest = month_start = 1.0
    no_buys = half = out = False
    sales: dict[int, str] = {}
    parts: dict[int, float] = {}  # shares to sell
    wanted: list[int] = []
    curve, invested, events = [], [], []

    for t in range(first, last + 1):
        # 1. Open: all sales, then the buys.
        for i, why in sales.items():
            a.close(i, open_[t, i], t, why)
        for i, shares in parts.items():
            a.sell(i, shares, open_[t, i])
            a.held[i].parts += 1
        # The value of each stock when we decided. A new stock counts with its buy value.
        value = {i: p.shares * close[t - 1, i] for i, p in a.held.items()}
        for i in wanted:
            if len(a.held) == r.stocks:
                break
            price = open_[t, i]
            stop = max(0.0, price - r.stop_ranges * ranges[t - 1, i])
            in_sector = sum(v for j, v in value.items() if sectors[j] == sectors[i])
            size = min(
                buy_size(price, stop, account, half, r),
                r.sector_buy * account - in_sector,
                a.cash / (1 + r.cost),
            )
            if size > r.smallest * account:
                a.buy(i, size, price, stop, t, account)
                value[i] = size

        # 2. During the day: the stops.
        for i in [i for i, p in a.held.items() if low[t, i] <= p.stop]:
            a.close(i, min(open_[t, i], a.held[i].stop), t, "stop")

        # 3. Close: count the money.
        if t > first and days[t].month != days[t - 1].month:
            month_start, no_buys = account, False
        value = {i: p.shares * close[t, i] for i, p in a.held.items()}
        account = a.cash + sum(value.values())
        highest = max(highest, account)
        curve.append(account)
        invested.append(sum(value.values()) / account)

        # 4. Limits.
        if not no_buys and account / month_start - 1 <= -r.month_loss:
            no_buys = True
            events.append((days[t], "month loss limit: no new buys this month"))
        loss = 1 - account / highest
        if not out and (loss >= r.half_size_loss) != half:
            half = not half
            text = "half size starts" if half else "half size ends"
            events.append((days[t], f"{text}: 10% below the highest value"))
        if not out and loss >= r.total_loss:
            out = True
            events.append((days[t], "total loss limit: sell all and stay out"))

        # 5. Decide for the next open.
        why = "total loss limit" if out else "sell vote"
        sales = {i: why for i in a.held if out or votes[t, i] <= r.sell_at}
        rest = {i: v for i, v in value.items() if i not in sales}
        keep = smaller_positions(rest, sectors, account, r)
        parts = {i: a.held[i].shares * (1 - part) for i, part in keep.items()}
        buys = [] if out or no_buys else np.flatnonzero(votes[t] >= r.buy_at)
        order = sorted(buys, key=lambda i: (-votes[t, i], -rank[t, i]))
        wanted = [i for i in order if i not in a.held]

    for i in list(a.held):
        a.close(i, close[last, i], last, "end of test")
    curve[-1] = a.cash
    index = days[first : last + 1]
    trades = [_trade(m, *done) for done in a.finished]
    return Result(pd.Series(curve, index), pd.Series(invested, index), trades, events)


def _trade(m: Market, i: int, p: Position, price: float, day: int, why: str) -> dict:
    days = m.close.index
    return {
        "stock": m.close.columns[i],
        "bought": days[p.day],
        "sold": days[day],
        "buy_price": p.price,
        "sell_price": price,
        "result": p.profit / p.size,
        "account": p.profit / p.account,
        "profit": p.profit,
        "signal": days[p.day - 1],
        "why": why,
        "parts": p.parts,
    }


class Lab3:
    """One market with its votes, so that many tests can use them again."""

    def __init__(self, market: Market, sectors: dict[str, str], period, first_filing_day: str):
        self.market, self.period = market, period
        self.sectors = [sectors[name] for name in market.close.columns]
        tables = all_votes(market, first_filing_day)
        self.votes = np.stack([table.to_numpy() for table in tables.values()])
        self.rank = factors.strength_rank(market, LEVELS).fillna(0).to_numpy()
        self.ranges = average_true_range(market, LEVELS.atr_days).to_numpy()
        days = market.close.index
        last = days.searchsorted(period[1], side="right")
        self.window = slice(days.searchsorted(period[0]), last)

    def test(self, votes: np.ndarray | None = None, rules: Rules = RULES, **change) -> Result:
        total = (self.votes if votes is None else votes).sum(axis=0)
        rules = replace(rules, **change)
        parts = (self.market, total, self.rank, self.ranges, self.sectors, rules, self.period)
        return run(*parts)

    def moved(self, days: int) -> np.ndarray:
        """All votes together, moved by this number of days inside the test period."""
        votes = self.votes.copy()
        votes[:, self.window] = np.roll(votes[:, self.window], days, axis=1)
        return votes
