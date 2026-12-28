"""Known weak points of the frozen version 2, in numbers. See ASSUMPTIONS.md. No rule changes."""

from functools import cache

import numpy as np
import pandas as pd

from . import analysis, data
from .analysis import Group
from .experiments import curve_numbers, sharpe
from .settings import SEALED_PERIOD


def bill_rate(days: pd.DatetimeIndex) -> pd.Series:
    """The daily rate of 13-week Treasury bills."""
    quotes, _ = data._quotes("%5EIRX", SEALED_PERIOD[1])
    return (quotes.close / 100 / 252).reindex(days).ffill().bfill()


def excess_sharpe(equity: pd.Series, rate: pd.Series, cash: pd.Series | float = 0.0) -> float:
    """The Sharpe above the bill rate. cash is the share of the account that earns this rate."""
    daily = equity.pct_change() - rate + rate * cash
    return float(daily.mean() / daily.std() * np.sqrt(252))


def largest_position(group: Group) -> tuple[str, float]:
    """The stock with the largest share of the account at any close."""
    close, equity, best = group.lab.market.close, group.result.equity, ("", 0.0)
    for trade in group.result.trades:
        days = equity.index[(equity.index >= trade["bought"]) & (equity.index < trade["sold"])]
        shares = trade["profit"] / trade["result"] / trade["buy_price"]
        share = float((shares * close.loc[days, trade["stock"]] / equity[days]).max())
        best = max(best, (trade["stock"], share), key=lambda pair: pair[1])
    return best


def best_two(group: Group) -> tuple[list[str], float]:
    """The two trades with the most profit, and their share of all profit."""
    trades = sorted(group.result.trades, key=lambda trade: trade["profit"], reverse=True)
    total = sum(trade["profit"] for trade in trades)
    return [t["stock"] for t in trades[:2]], sum(t["profit"] for t in trades[:2]) / total


def without(group: Group, stocks: list[str]) -> tuple[float, float]:
    """Profit per year of version 2 and of buy and hold, without these stocks."""
    market, window, votes = group.lab.market, group.lab.window, group.lab.votes.copy()
    votes[:, :, [market.close.columns.get_loc(stock) for stock in stocks]] = -1
    keep = market.close.columns.drop(stocks)
    rise = market.close[keep].iloc[window] / market.open[keep].iloc[window.start]
    hold = rise.mean(axis=1) * (1 - group.lab.settings.cost_per_side)
    curves = (group.lab.test(votes=votes).equity, hold)
    return tuple(float(curve_numbers(curve)["yearly"]) for curve in curves)


@cache
def moved_together(number: int) -> tuple[float, float]:
    """Move all five factors by the same time, so that they stay together. All possible moves.

    The result is the share of these runs that version 2 beats: in Sharpe, and in worst drop.
    """
    group = analysis.load(number)
    lab, own = group.lab, curve_numbers(group.result.equity)
    length = lab.window.stop - lab.window.start
    runs = []
    for days in range(60, length - 60):
        votes = lab.votes.copy()
        votes[:, lab.window] = np.roll(votes[:, lab.window], days, axis=1)
        runs.append(curve_numbers(lab.test(votes=votes).equity))
    better = [run["sharpe"] < own["sharpe"] for run in runs]
    smaller = [run["drawdown"] < own["drawdown"] for run in runs]
    return float(np.mean(better)), float(np.mean(smaller))


def together(groups: list[Group], key: str) -> pd.Series:
    """The value of one dollar with equal money in each group. key: v2 or hold."""
    return pd.concat([group.equity[key] for group in groups], axis=1).mean(axis=1)


def line(name: str, equity: pd.Series) -> None:
    n = curve_numbers(equity)
    print(f"{name:26s} {n['yearly']:6.1%} a year   worst drop {-n['drawdown']:5.1%}")


def show() -> None:
    groups = analysis.load_all()
    days = groups[0].result.equity.index
    rate = bill_rate(days)
    print(f"Treasury bills paid {rate.mean() * 252:.1%} a year.")
    for group in groups:
        cash = 1 - group.result.invested.shift(1)
        own, hold = group.equity["v2"], group.equity["hold"]
        (stock, share), (names, part) = largest_position(group), best_two(group)
        ours, theirs = without(group, names)
        print(f"\nGroup {group.number}")
        print(f"  Sharpe, rate 0:           version 2 {sharpe(own):.2f}, hold {sharpe(hold):.2f}")
        print(f"  Sharpe above bills:       version 2 {excess_sharpe(own, rate):.2f}", end="")
        print(f", with interest {excess_sharpe(own, rate, cash):.2f}", end="")
        print(f", hold {excess_sharpe(hold, rate):.2f}")
        print(f"  Largest position:         {stock}, {share:.0%} of the account")
        print(f"  Best two trades:          {names[0]} and {names[1]}, {part:.0%} of the profit")
        print(f"  Without these stocks:     version 2 {ours:.1%} a year, hold {theirs:.1%}")
        sharpes, drops = moved_together(group.number)
        print(f"  All votes moved together: better Sharpe than {sharpes:.0%} of the runs", end="")
        print(f", smaller worst drop than {drops:.0%}", flush=True)
    print("\nAll three groups together, equal money in each")
    for name, key in {"version 2": "v2", "buy and hold": "hold"}.items():
        line(name, together(groups, key))
    fund = data.fetch_prices("SPY", SEALED_PERIOD[1]).loc[days[0] : days[-1]]
    line("SPY (S&P 500 fund)", fund.close / fund.open.iloc[0] * 0.999)
