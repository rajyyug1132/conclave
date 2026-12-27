"""Collect the curves, votes and trades for the demo page: web/data.json and trades_v2.csv."""

import json
from itertools import product

import numpy as np
import pandas as pd

from . import data, v2
from .backtest import Result
from .experiments import Lab, curve_numbers
from .factors import NAMES
from .report import ROOT, WEB, plain, year_returns
from .settings import MAIN, OPEN_PERIOD, SEALED_PERIOD

# The words for each vote, in the order +1, 0, -1.
WORDS = {
    "trend": (
        "price is above its 200-day average",
        "price is near its 200-day average",
        "price is below its 200-day average",
    ),
    "strength": (
        "6-month return is in the top third",
        "6-month return is in the middle",
        "6-month return is in the bottom third",
    ),
    "dip": (
        "price fell more than normal this week",
        "this week's move is normal",
        "price rose more than normal this week",
    ),
    "calm": (
        "price moves are smaller than normal",
        "price moves are normal",
        "price moves are larger than normal",
    ),
    "heartbeat": (
        "no unplanned SEC report for 30 days",
        "a normal number of SEC reports",
        "more unplanned SEC reports than normal",
    ),
    "profit growth": (
        "profit grew more than 10% in one year",
        "profit changed by less than 10%, or there is no report",
        "profit fell more than 10% in one year",
    ),
}
REASONS = {name: dict(zip((1, 0, -1), words, strict=True)) for name, words in WORDS.items()}
LIMITS = (
    "risk_per_trade",
    "month_loss_limit",
    "total_loss_limit",
    "max_positions",
    "max_position",
)


# ---- Words, also for the command "explain" ----


def with_vote(names, votes, wanted: int) -> list[str]:
    return [name for name, vote in zip(names, votes, strict=True) if vote == wanted]


def reason(votes) -> str:
    """For example: +4 votes. For: price is above ... Against: ..."""

    def side(wanted: int) -> str:
        return ", ".join(REASONS[name][wanted] for name in with_vote(NAMES, votes, wanted))

    return f"{sum(votes):+d} votes. For: {side(1) or 'none'}. Against: {side(-1) or 'none'}."


def decision(total: int) -> str:
    if total >= MAIN.buy_at:
        return "BUY"
    return "SELL" if total <= MAIN.sell_at else "STAY OUT"


# ---- Small formats ----


def pack(votes: np.ndarray) -> str:
    """The five votes of each day as two characters, for a small file. web/js/votes.js reads them.

    The first character holds votes 1 to 4 in base 3, and the second holds vote 5.
    """
    first = [chr(35 + int(sum((day[k] + 1) * 3**k for k in range(4)))) for day in votes.T]
    second = ["012"[int(day[4]) + 1] for day in votes.T]
    return "".join(a + b for a, b in zip(first, second, strict=True))


def date(day) -> str:
    return f"{day:%Y-%m-%d}"


def weekly(count: int) -> np.ndarray:
    """One point per week and the last day, to keep the file small."""
    return np.unique(np.append(np.arange(0, count, 5), count - 1))


def curve(equity: pd.Series) -> list[float]:
    return [round(float(v), 4) for v in equity.to_numpy()[weekly(len(equity))]]


def signal_votes(lab: Lab, trade: dict) -> list[int]:
    """The five votes on the day of the decision, one day before the trade."""
    close = lab.market.close
    day, stock = close.index.get_loc(trade["signal"]), close.columns.get_loc(trade["stock"])
    return [int(vote) for vote in lab.votes[:, day, stock]]


def all_votes(lab: Lab) -> dict[str, str]:
    votes = lab.votes[:, lab.window]
    return {name: pack(votes[:, :, i]) for i, name in enumerate(lab.market.close.columns)}


# ---- Version 1 ----


def switches(lab: Lab) -> dict:
    """The result for each combination of factors that are on. "11111" has all five."""
    found = {}
    for keep in product("01", repeat=5):
        muted = with_vote(NAMES, keep, "0")
        if len(muted) == 5:
            continue
        equity = lab.without(*muted).equity
        result = plain(curve_numbers(equity))
        shown = {key: result[key] for key in ("yearly", "sharpe", "drawdown")}
        found["".join(keep)] = {"curve": curve(equity)} | shown
    return found


def version1_trade(lab: Lab, trade: dict) -> dict:
    return {
        "stock": trade["stock"],
        "bought": date(trade["bought"]),
        "sold": date(trade["sold"]),
        "buy": round(trade["buy_price"], 2),
        "sell": round(trade["sell_price"], 2),
        "result": round(trade["result"], 4),
        "why": trade["why"],
        "votes": signal_votes(lab, trade),
    }


def version1(period) -> dict:
    lab = Lab(data.load(), period)
    days = lab.market.close.index[lab.window]
    return {
        "days": [date(d) for d in days[weekly(len(days))]],
        "hold": curve(lab.buy_and_hold()),
        "switches": switches(lab),
        "all_days": [date(d) for d in days],
        "votes": all_votes(lab),
        "trades": [version1_trade(lab, t) for t in lab.test().trades],
    }


# ---- Version 2 ----


def risk_used(result: Result) -> dict:
    """How often each limit stopped the system, and how much of the money it used."""
    held = [
        sum(t["bought"] <= day < t["sold"] for t in result.trades) for day in result.equity.index
    ]
    sizes = [t["account"] / t["result"] for t in result.trades]  # share of the account at the buy
    texts = [text for _, text in result.events]
    return {
        "month": sum("month" in text for text in texts),
        "total": sum("total" in text for text in texts),
        "stocks": max(held),
        "average_stocks": round(float(np.mean(held)), 1),
        "average_size": round(float(np.mean(sizes)), 3),
    }


def version2_trade(trade: dict, votes: list[int]) -> dict:
    return {
        "stock": trade["stock"],
        "bought": date(trade["bought"]),
        "sold": date(trade["sold"]),
        "result": round(trade["result"], 4),
        "why": trade["why"],
        "votes": votes,
    }


def csv_row(group: int, trade: dict, votes: list[int]) -> dict:
    return {
        "group": group,
        "stock": trade["stock"],
        "bought": date(trade["bought"]),
        "sold": date(trade["sold"]),
        "result": f"{trade['result']:.2%}",
        "votes": f"{sum(votes):+d}",
        "votes_for": " + ".join(with_vote(v2.CHOSEN, votes, 1)) or "none",
        "votes_against": " + ".join(with_vote(v2.CHOSEN, votes, -1)) or "none",
        "sold_because": trade["why"],
    }


def version2() -> dict:
    """The 87 new stocks in 2023 to 2026. Also writes trades_v2.csv."""
    rules = v2.MAIN_V2
    found = {
        "names": v2.CHOSEN,
        "buy": rules.buy_at,
        "sell": rules.sell_at,
        "limits": {name: getattr(rules, name) for name in LIMITS},
        "groups": [],
        "votes": {},
        "trades": [],
    }
    rows = []
    for group in range(1, v2.GROUPS + 1):
        market, facts = v2.load(data.DATA / f"new{group}")
        lab = v2.Lab2(market, facts, v2.CHOSEN, SEALED_PERIOD, rules)
        result = lab.test()
        equities = {
            "v2": result.equity,
            "v1": Lab(market, SEALED_PERIOD, MAIN).test().equity,
            "hold": lab.buy_and_hold(),
        }
        days = market.close.index[lab.window]
        found["all_days"] = [date(d) for d in days]
        found["days"] = [date(d) for d in days[weekly(len(days))]]
        found["groups"].append(
            {name: curve(equity) for name, equity in equities.items()}
            | {
                "stocks": list(market.close.columns),
                "reached": risk_used(result),
                "years": {name: plain(year_returns(e)) for name, e in equities.items()},
            }
        )
        found["votes"] |= all_votes(lab)
        for trade in result.trades:
            votes = signal_votes(lab, trade)
            rows.append(csv_row(group, trade, votes))
            found["trades"].append(version2_trade(trade, votes))
    pd.DataFrame(rows).to_csv(ROOT / "trades_v2.csv", index=False)
    return found


def write(built: dict, seal: dict | None, sealed: dict | None, second: dict | None) -> None:
    page = {
        "names": NAMES,
        "reasons": REASONS,
        "buy": MAIN.buy_at,
        "sell": MAIN.sell_at,
        "open": built,
        "open_page": version1(OPEN_PERIOD),
        "seal": seal,
        "sealed": sealed,
        "v2": second,
    }
    if sealed:
        page["sealed_page"] = version1(sealed["period"])
    if second:
        page["v2_page"] = version2()
    WEB.mkdir(exist_ok=True)
    (WEB / "data.json").write_text(json.dumps(page, separators=(",", ":")))
