"""Five factors. Each one gives a table of votes: one row per day, one column per stock, values -1, 0, +1."""
import numpy as np
import pandas as pd

from .data import Market
from .settings import PLANNED_ITEMS, SERIOUS_ITEMS, Settings

NAMES = ["trend", "strength", "dip", "calm", "heartbeat"]


def _votes(value: pd.DataFrame, good, bad) -> pd.DataFrame:
    """+1 where good, -1 where bad, 0 for all other cells and for missing data."""
    return pd.DataFrame(np.where(good, 1, np.where(bad, -1, 0)), index=value.index, columns=value.columns).where(value.notna(), 0).astype(int)


def trend(m: Market, s: Settings) -> pd.DataFrame:
    gap = m.close / m.close.rolling(s.trend_days).mean() - 1
    return _votes(gap, gap > s.trend_band, gap < -s.trend_band)


def strength_rank(m: Market, s: Settings) -> pd.DataFrame:
    past = m.close.shift(s.strength_skip)
    return (past / past.shift(s.strength_days) - 1).rank(axis=1, pct=True)


def strength(m: Market, s: Settings) -> pd.DataFrame:
    rank = strength_rank(m, s)
    return _votes(rank, rank > 2 / 3, rank <= 1 / 3)


def dip(m: Market, s: Settings) -> pd.DataFrame:
    normal = m.close.pct_change().rolling(s.dip_normal_days).std() * np.sqrt(s.dip_days)
    move = m.close.pct_change(s.dip_days) / normal
    return _votes(move, move <= -s.dip_size, move >= s.dip_size)


def calm(m: Market, s: Settings) -> pd.DataFrame:
    recent = m.close.pct_change().rolling(s.calm_days).std()
    ratio = recent / recent.rolling(s.calm_normal_days).median()
    return _votes(ratio, ratio < s.calm_low, ratio > s.calm_high)


def heartbeat(m: Market, s: Settings) -> pd.DataFrame:
    """A report counts from the day after its filing date, so we never act before the public could read it."""
    codes = m.filings["items"].str.split(",").map(set)
    counted = codes.map(lambda c: bool(c & SERIOUS_ITEMS) if s.filing_serious_only else not c & PLANNED_ITEMS)
    days = pd.date_range("2011-06-01", m.close.index[-1])
    daily = m.filings[counted].groupby(["date", "ticker"]).size().unstack().reindex(index=days, columns=m.close.columns).fillna(0)
    recent = daily.rolling(s.filing_days).sum().shift(1)
    normal = daily.rolling(s.filing_normal_days).mean().shift(1 + s.filing_days) * s.filing_days
    limit = normal + s.filing_size * np.sqrt(normal)
    recent, limit = recent.where(normal.notna()).reindex(m.close.index), limit.reindex(m.close.index)
    if s.filing_serious_only:  # one serious report is enough if the company rarely has them; silence is not a reason to buy
        return _votes(recent, False, (recent >= 1) & (recent >= limit))
    return _votes(recent, recent == 0, (recent >= 2) & (recent >= limit))


def all_votes(m: Market, s: Settings) -> dict[str, pd.DataFrame]:
    return {f.__name__: f(m, s) for f in (trend, strength, dip, calm, heartbeat)}
