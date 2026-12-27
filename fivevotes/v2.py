"""Version 2. The plan is in V2_PLAN.md. Version 1 stays unchanged in the other files."""
from dataclasses import replace
from pathlib import Path
import time

import numpy as np
import pandas as pd

from . import data, factors
from .backtest import average_true_range
from .data import DATA, Market
from .experiments import Lab
from .factors import _votes
from .settings import OPEN_PERIOD, STOCKS, Settings

BASE = Settings(stop_moves_up=False, stop_in_atr=8, max_position=0.10, max_positions=12, month_loss_limit=0.05, total_loss_limit=0.20)
CUT_OFFS = [(2, 0), (2, -1), (3, 0), (3, -1)]
TAGS = {"profit": ["NetIncomeLoss", "ProfitLoss"], "shares": ["WeightedAverageNumberOfDilutedSharesOutstanding"]}


def fetch_facts(ticker: str, companies: list[int], last_day: str) -> list[dict]:
    """Change against one year before, for profit and share count. Both numbers come from the same report."""
    rows = []
    for company in companies:
        facts = data._get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{company:010d}.json")["facts"].get("us-gaap", {})
        for name, tags in TAGS.items():
            entries = pd.DataFrame([e for tag in tags for unit in facts.get(tag, {}).get("units", {}).values() for e in unit if "start" in e][:200000])
            if entries.empty:
                continue
            entries = entries[entries.form.isin(["10-Q", "10-K"]) & (entries.filed <= last_day)]
            days = (pd.to_datetime(entries.end) - pd.to_datetime(entries.start)).dt.days
            entries = entries[np.where(entries.form == "10-K", days.between(350, 380), days.between(80, 100))]
            for (_, filed), report in entries.groupby(["accn", "filed"]):
                now = report.loc[pd.to_datetime(report.end).idxmax()]
                gap = (pd.Timestamp(now.end) - pd.to_datetime(report.end)).dt.days
                before = report[gap.between(350, 380)]
                if len(before) and before.val.iloc[0] != 0:
                    rows.append(dict(ticker=ticker, date=filed, name=name, change=(now.val - before.val.iloc[0]) / abs(before.val.iloc[0])))
    return rows


def _latest(m: Market, facts: pd.DataFrame, name: str) -> pd.DataFrame:
    """The newest reported change, from the day after the filing date, for at most 200 days."""
    table = facts[facts.name == name].groupby(["date", "ticker"]).change.last().unstack()
    days = pd.date_range(facts.date.min(), m.close.index[-1])
    return table.reindex(index=days, columns=m.close.columns).ffill(limit=200).shift(1).reindex(m.close.index)


def candidates(m: Market, facts: pd.DataFrame, s: Settings = BASE) -> dict[str, pd.DataFrame]:
    high = m.close / m.close.rolling(252).max() - 1
    steady = m.close.pct_change().rolling(252).std().rank(axis=1, pct=True)
    profit, shares = _latest(m, facts, "profit"), _latest(m, facts, "shares")
    return factors.all_votes(m, s) | {
        "year high": _votes(high, high > -0.05, high < -0.20),
        "steady": _votes(steady, steady <= 1 / 3, steady > 2 / 3),
        "profit growth": _votes(profit, profit > 0.10, profit < -0.10),
        "share shrink": _votes(shares, shares < -0.01, shares > 0.01),
        "serious filings": factors.heartbeat(m, replace(s, filing_serious_only=True)),
    }


def alone(m: Market, votes: pd.DataFrame, period) -> pd.Series:
    """Monthly correlation between the votes and the return of the next 21 trading days, open to open."""
    ahead = (m.open.shift(-22) / m.open.shift(-1) - 1).loc[period[0]:period[1]].iloc[::21]
    ahead = ahead[ahead.notna().all(axis=1)]
    return votes.loc[ahead.index].corrwith(ahead, axis=1).fillna(0)


def t_value(x: pd.Series) -> float:
    return float(x.mean() / x.std() * np.sqrt(len(x))) if x.std() > 0 else 0.0


def choose(votes: dict, scores: dict, period, count: int = 5) -> list[str]:
    flat = pd.DataFrame({n: v.loc[period[0]:period[1]].to_numpy().ravel() for n, v in votes.items()}).corr()
    picked = []
    for name in sorted(scores, key=scores.get, reverse=True):
        if len(picked) < count and all(flat.loc[name, p] <= 0.6 for p in picked):
            picked.append(name)
    return picked


class Lab2(Lab):
    """The same tests as version 1, with the chosen five factors."""

    def __init__(self, market: Market, facts: pd.DataFrame, names: list[str], period, settings: Settings = BASE):
        self.market, self.period, self.settings, self.names = market, period, settings, names
        votes = candidates(market, facts, settings)
        self.votes = np.stack([votes[n].to_numpy() for n in names])
        self.rank = factors.strength_rank(market, settings).fillna(0).to_numpy()
        self.atr = average_true_range(market, settings.atr_days).to_numpy()
        days = market.close.index
        self.window = slice(days.searchsorted(period[0]), days.searchsorted(period[1], side="right"))


def load(folder: Path) -> tuple[Market, pd.DataFrame]:
    return data.load(folder), pd.read_csv(folder / "facts.csv", parse_dates=["date"])


def fetch_old_facts() -> None:
    rows = []
    for ticker, companies in STOCKS.items():
        rows += fetch_facts(ticker, companies, OPEN_PERIOD[1])
        time.sleep(0.2)
    pd.DataFrame(rows).to_csv(DATA / "facts.csv", index=False)
