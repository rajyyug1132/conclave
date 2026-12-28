"""The measured value behind each vote, for example "4.2% above the 200-day average".

factors.py and v2.py give only the votes, and they are frozen. So this file measures again, and
votes_from() must give the same votes. tests/test_values.py and page.py check that.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .data import Market
from .factors import strength_rank
from .settings import PLANNED_ITEMS, Settings
from .v2 import _latest


@dataclass(frozen=True)
class Measure:
    label: str  # what we measure
    kind: str  # how to write it: percent, number, times, share or count
    plus: str  # when the vote is +1
    minus: str  # when the vote is -1
    # For the ruler on the page, from "against" to "for": the left end, the level for -1,
    # the level for +1, and the right end.
    ruler: tuple[float, float, float, float]


MEASURES = {
    "trend": Measure(
        "from the 200-day average",
        "percent",
        "above +2%",
        "below -2%",
        (-0.3, -0.02, 0.02, 0.3),
    ),
    "strength": Measure(
        "place in the group (100% is best)",
        "share",
        "above 66.7%",
        "33.3% or lower",
        (0, 1 / 3, 2 / 3, 1),
    ),
    "dip": Measure(
        "normal moves in 5 days", "number", "-1.00 or lower", "+1.00 or higher", (3, 1, -1, -3)
    ),
    "calm": Measure(
        "the normal price movement", "times", "below 0.90", "above 1.30", (2, 1.3, 0.9, 0.4)
    ),
    "heartbeat": Measure(
        "unplanned SEC reports in 30 days",
        "count",
        "0",
        "2 or more, and far above normal",
        (6, 2, 0, 0),
    ),
    "profit growth": Measure(
        "profit against one year before",
        "percent",
        "above +10%",
        "below -10%",
        (-0.5, -0.1, 0.1, 0.5),
    ),
}


def written(name: str, value: float) -> str:
    """The value in words. web/js/decisions.js writes it in the same way."""
    if pd.isna(value):
        return "no data"
    match MEASURES[name].kind:
        case "percent" if abs(value) >= 10:
            return f"{'+' if value > 0 else '-'}999% or more"
        case "percent":
            return f"{value:+z.2%}"  # z: write -0.00 as +0.00
        case "share":
            return f"{value:.1%}"
        case "number":
            return f"{value:+z.2f}"
        case "times":
            return f"{value:.2f} times"
    return f"{value:.0f}"


FIRST_FILING_DAY = "2011-06-01"  # as in factors.py; version 3 has another day


def _reports(m: Market, s: Settings, first_day: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Unplanned reports in the last 30 days, and the number that is too many for this company."""
    planned = m.filings["items"].str.split(",").map(lambda items: bool(PLANNED_ITEMS & set(items)))
    days = pd.date_range(first_day, m.close.index[-1])
    daily = m.filings[~planned].groupby(["date", "ticker"]).size().unstack()
    daily = daily.reindex(index=days, columns=m.close.columns).fillna(0)
    recent = daily.rolling(s.filing_days).sum().shift(1)
    normal = daily.rolling(s.filing_normal_days).mean().shift(1 + s.filing_days) * s.filing_days
    limit = normal + s.filing_size * np.sqrt(normal)
    recent = recent.where(normal.notna())
    return recent.reindex(m.close.index), limit.reindex(m.close.index)


def measure(
    m: Market, s: Settings, facts: pd.DataFrame | None = None, first_day: str = FIRST_FILING_DAY
) -> dict[str, pd.DataFrame]:
    """One table for each factor: one row for each day, one column for each stock."""
    daily = m.close.pct_change()
    movement = daily.rolling(s.calm_days).std()
    values = {
        "trend": m.close / m.close.rolling(s.trend_days).mean() - 1,
        "strength": strength_rank(m, s),
        "dip": m.close.pct_change(s.dip_days)
        / (daily.rolling(s.dip_normal_days).std() * np.sqrt(s.dip_days)),
        "calm": movement / movement.rolling(s.calm_normal_days).median(),
        "heartbeat": _reports(m, s, first_day)[0],
    }
    if facts is not None:
        values["profit growth"] = _latest(m, facts, "profit")
    return values


def votes_from(
    name: str, value: pd.DataFrame, m: Market, s: Settings, first_day: str = FIRST_FILING_DAY
) -> pd.DataFrame:
    """The vote that belongs to each value."""
    match name:
        case "trend":
            good, bad = value > s.trend_band, value < -s.trend_band
        case "strength":
            good, bad = value > 2 / 3, value <= 1 / 3
        case "dip":
            good, bad = value <= -s.dip_size, value >= s.dip_size
        case "calm":
            good, bad = value < s.calm_low, value > s.calm_high
        case "heartbeat":
            good, bad = value == 0, (value >= 2) & (value >= _reports(m, s, first_day)[1])
        case "profit growth":
            good, bad = value > 0.10, value < -0.10
        case _:
            raise KeyError(name)
    return good.astype(int) - bad.astype(int)
