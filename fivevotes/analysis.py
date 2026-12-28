"""Run version 2 again on the three new groups, and measure more than RESULT_V2.json holds.

The rules are frozen. Nothing here is used to choose a rule.
"""

import json
import time
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from . import data, v2, v3
from .backtest import Result
from .experiments import Lab, numbers, sharpe
from .settings import MAIN, OPEN_PERIOD, SEALED_PERIOD

COSTS = (0.0005, 0.001, 0.002, 0.005)


@dataclass
class Group:
    number: int
    facts: pd.DataFrame
    lab: v2.Lab2
    result: Result
    equity: dict[str, pd.Series]  # v2, v1, hold, and same: hold with the same money in stocks
    winners: dict[str, float]  # share of the positions that made a profit


def load(number: int) -> Group:
    market, facts = v2.load(data.DATA / f"new{number}")
    lab = v2.Lab2(market, facts, v2.CHOSEN, SEALED_PERIOD, v2.MAIN_V2)
    first = Lab(market, SEALED_PERIOD, MAIN).test()
    result = lab.test()
    equity = {
        "v2": result.equity,
        "v1": first.equity,
        "hold": lab.buy_and_hold(),
        "same": lab.buy_and_hold(float(result.invested.mean())),
    }
    rise = market.close.iloc[lab.window].iloc[-1] / market.open.iloc[lab.window.start]
    winners = {"v2": won(result), "v1": won(first), "hold": float((rise > 1).mean())}
    return Group(number, facts, lab, result, equity, winners | {"same": winners["hold"]})


def load_all() -> list[Group]:
    return [load(number) for number in range(1, v2.GROUPS + 1)]


def won(result: Result) -> float:
    return float(np.mean([trade["profit"] > 0 for trade in result.trades]))


def volatility(equity: pd.Series) -> float:
    """The normal daily move, as a yearly number."""
    return float(equity.pct_change().std() * np.sqrt(252))


def years(equity: pd.Series) -> float:
    return len(equity) / 252


def sizes(result: Result) -> list[float]:
    """The share of the account in each position, on the day of the buy."""
    return [trade["account"] / trade["result"] for trade in result.trades]


def held_each_day(result: Result) -> list[int]:
    days = result.equity.index
    return [sum(t["bought"] <= day < t["sold"] for t in result.trades) for day in days]


def turnover(result: Result) -> float:
    """All buys of one year. 1.0 means that they add up to the full account."""
    return sum(sizes(result)) / years(result.equity)


def with_costs(group: Group) -> dict[float, float]:
    """Profit per year if each buy and each sell costs more or less."""
    found = {}
    for cost in COSTS:
        equity = group.lab.test(replace(v2.MAIN_V2, cost_per_side=cost)).equity
        found[cost] = float(equity.iloc[-1] ** (1 / years(equity)) - 1)
    return found


def old_stocks() -> v2.Lab2:
    """Version 2 on the 29 old stocks in 2014 to 2022. The data stops at the end of 2022."""
    market, facts = v2.load(data.DATA)
    last_day = OPEN_PERIOD[1]
    market, facts = market.cut(last_day), facts[facts.date <= last_day]
    return v2.Lab2(market, facts, v2.CHOSEN, OPEN_PERIOD, v2.MAIN_V2)


def factor_alone(lab: v2.Lab2, k: int) -> float:
    """The score of one factor, as in V2_PLAN.md: does a higher vote mean a higher next month?"""
    close = lab.market.close
    votes = pd.DataFrame(lab.votes[k], index=close.index, columns=close.columns)
    return v2.t_value(v2.alone(lab.market, votes, lab.period))


def sharpe_without(lab: v2.Lab2, k: int) -> float:
    """The Sharpe of version 2 if one factor always votes 0."""
    votes = lab.votes.copy()
    votes[k] = 0
    return sharpe(lab.test(votes=votes).equity)


def factors_and_rules(number: int, period) -> dict[str, dict]:
    """The factors of versions 1 and 2, each with the rules of versions 1 and 2."""
    market, facts = v2.load(data.DATA / f"new{number}")
    old, new = Lab(market, period, MAIN), v2.Lab2(market, facts, v2.CHOSEN, period, v2.MAIN_V2)
    return {
        "version 1": numbers(old.test(MAIN)),
        "old factors, new rules": numbers(old.test(v2.MAIN_V2)),
        "new factors, old rules": numbers(new.test(MAIN)),
        "version 2": numbers(new.test(v2.MAIN_V2)),
    }


def industry_codes() -> dict[str, str]:
    """The SEC industry code (SIC) of the 87 stocks of version 2."""
    file = data.DATA / "sic.json"
    if not file.exists():
        ids, codes = json.loads(v2.UNIVERSE.read_text())["companies"], {}
        for name in sum(v2.open_new()["groups"], []):
            company = data._get(f"https://data.sec.gov/submissions/CIK{ids[name]:010d}.json")
            codes[name] = company["sic"]
            time.sleep(0.15)
        file.write_text(json.dumps(codes))
    return json.loads(file.read_text())


def version_3_known(number: int, period) -> v3.Lab3:
    """Version 3 on a group of version 2, in years that we already knew."""
    market = data.load(data.DATA / f"new{number}")
    codes = industry_codes()
    sectors = {name: codes[name][:2] for name in market.close.columns}
    return v3.Lab3(market, sectors, period, "2011-06-01")


def stops(result: Result) -> list[dict]:
    return [trade for trade in result.trades if trade["why"] == "stop"]


def next_day_only(group: Group) -> bool:
    """True if each buy happened on the trading day after its decision."""
    days = group.lab.market.close.index
    return all(
        days.get_loc(t["bought"]) == days.get_loc(t["signal"]) + 1 for t in group.result.trades
    )


NO_BUY = {
    "m": "The loss limit of the month stopped all new buys.",
    "w": "The system sold all and waited, after the total loss limit.",
    "f": "All 12 places were in use, or went to stocks with more votes.",
    "e": "The test ended on this day.",
}


def no_buys(group: Group) -> tuple[str, list[str]]:
    """Why a stock with a buy vote was not bought: one letter of NO_BUY for each day.

    We find this again from the trades and the limits, because the frozen simulation does not
    save it. The second result lists the cases without a clear reason. It must be empty.
    """
    result, lab = group.result, group.lab
    days = result.equity.index
    rules = v2.MAIN_V2
    total = lab.votes[:, lab.window].sum(axis=0).T
    place = {stock: i for i, stock in enumerate(lab.market.close.columns)}
    blocked, waiting = np.zeros(len(days), bool), np.zeros(len(days), bool)
    months = days.to_period("M")
    for day, text in result.events:
        t = days.get_loc(day)
        if "month" in text:
            blocked[t:] |= months[t:] == months[t]
        else:
            waiting[t : t + rules.wait_days] = True
    letters, unclear = [], []
    for t, day in enumerate(days):
        held = {x["stock"] for x in result.trades if x["bought"] <= day < x["sold"]}
        bought = {x["stock"] for x in result.trades if x["signal"] == day}
        missed = [
            stock
            for stock, i in place.items()
            if total[i, t] >= rules.buy_at and stock not in held | bought
        ]
        sales = sum(total[place[stock], t] <= rules.sell_at for stock in held)
        free = rules.max_positions - len(held) + sales
        if t == len(days) - 1:
            letter = "e"
        elif waiting[t]:
            letter = "w"
        elif blocked[t]:
            letter = "m"
        elif len(bought) >= free:
            letter = "f"
        else:
            letter = " "
            if missed:
                unclear.append(f"{day:%Y-%m-%d} {missed}")
        if letter in "wme" and bought:
            unclear.append(f"{day:%Y-%m-%d} bought {bought}")
        letters.append(letter if missed else " ")
    return "".join(letters), unclear
