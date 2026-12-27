"""Run the system, its nine versions and the fair comparisons. Every run is written to runs.log."""
from dataclasses import replace
from datetime import datetime, timezone
from math import ceil
from pathlib import Path

import numpy as np
import pandas as pd

from .backtest import Result, average_true_range, run
from .data import Market
from .factors import NAMES, all_votes, strength_rank
from .settings import MAIN, VERSIONS, Settings

LOG = Path(__file__).resolve().parent.parent / "runs.log"


class Lab:
    """Holds the votes of one market, so that many tests can use them again."""

    def __init__(self, market: Market, period, settings: Settings = MAIN):
        self.market, self.period, self.settings = market, period, settings
        self.votes = np.stack([v.to_numpy() for v in all_votes(market, settings).values()])  # factor, day, stock
        self.rank = strength_rank(market, settings).fillna(0).to_numpy()
        self.atr = average_true_range(market, settings.atr_days).to_numpy()
        days = market.close.index
        self.window = slice(days.searchsorted(period[0]), days.searchsorted(period[1], side="right"))

    def test(self, settings: Settings | None = None, votes=None, note: str = "") -> Result:
        settings = settings or self.settings
        if note:
            with LOG.open("a") as log:
                log.write(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} {settings.fingerprint()} {self.period[0]}..{self.period[1]} {note}\n")
        score = (self.votes if votes is None else votes).sum(axis=0)
        return run(self.market, score, self.rank, self.atr, settings, self.period)

    def without(self, *muted: str) -> Result:
        """Mute some factors. The buy level stays at the same share of the votes: 3 of 5."""
        keep = [i for i, n in enumerate(NAMES) if n not in muted]
        s = replace(self.settings, buy_at=max(1, ceil(self.settings.buy_at / len(NAMES) * len(keep))))
        return self.test(s, self.votes[keep], note=f"without {'+'.join(muted) or 'nothing'}")

    def shuffled(self, factors, runs: int, seed: int = 7) -> np.ndarray:
        """Move the votes of some factors to other dates. They keep their pattern but lose their timing."""
        rng, ratios = np.random.default_rng(seed), []
        length = self.window.stop - self.window.start
        for _ in range(runs):
            votes = self.votes.copy()
            for f in factors:
                k = NAMES.index(f)
                votes[k, self.window] = np.roll(votes[k, self.window], rng.integers(60, length - 60), axis=0)
            ratios.append(sharpe(self.test(votes=votes).equity))
        return np.array(ratios)

    def buy_and_hold(self, share: float = 1.0) -> pd.Series:
        """Equal money in every stock on day one. With share < 1, the rest stays in cash every day."""
        opened = self.market.open.iloc[self.window.start]
        close = self.market.close.iloc[self.window]
        curve = (close / opened).mean(axis=1) * (1 - self.settings.cost_per_side)
        if share == 1:
            return curve
        moves = curve.pct_change().fillna(curve.iloc[0] - 1)
        return (1 + share * moves).cumprod()


def sharpe(equity: pd.Series) -> float:
    daily = equity.pct_change().dropna()
    return float(daily.mean() / daily.std() * np.sqrt(252)) if daily.std() > 0 else 0.0


def curve_numbers(equity: pd.Series) -> dict:
    years = len(equity) / 252
    months = equity.resample("ME").last().pct_change().fillna(equity.resample("ME").last().iloc[0] - 1)
    return dict(total=equity.iloc[-1] - 1, yearly=equity.iloc[-1] ** (1 / years) - 1, sharpe=sharpe(equity),
                drawdown=float((equity / equity.cummax().clip(lower=1) - 1).min()), months=len(months),
                best_month=float(months.max()), worst_month=float(months.min()), month_hits=float((months >= MAIN.month_target).mean()))


def numbers(r: Result) -> dict:
    t = pd.DataFrame(r.trades)
    wins, losses = t[t.profit > 0], t[t.profit <= 0]
    return curve_numbers(r.equity) | dict(
        trades=len(t), win_rate=len(wins) / len(t), average_win=wins.result.mean(), average_loss=losses.result.mean(),
        profit_factor=wins.profit.sum() / -losses.profit.sum(), worst_trade=t.account.min(), invested=float(r.invested.mean()),
        days_held=float((t.sold - t.bought).dt.days.mean()), limit_events=len(r.events))
