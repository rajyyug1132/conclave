"""Volume and market regime, tested alone on the old stocks in 2014 to 2022. The plan is in
ASSUMPTIONS.md. Version 2 is frozen, so this result does not change it."""

import time

import numpy as np
import pandas as pd

from . import data, v2
from .data import Market
from .factors import _votes
from .settings import OPEN_PERIOD, STOCKS

FILE = data.DATA / "volume.csv"


def volume(m: Market, traded: pd.DataFrame) -> pd.DataFrame:
    """A move of 20 days with high volume. It votes with the direction of the move."""
    busy = traded.rolling(20).mean() / traded.rolling(250).mean()
    move = m.close.pct_change(20)
    known = move.where(busy.notna())
    return _votes(known, (busy >= 1.2) & (move > 0), (busy >= 1.2) & (move < 0))


def regime(m: Market) -> pd.Series:
    """One vote for all stocks: the average stock against its own 200-day average."""
    average = (m.close / m.close.iloc[0]).mean(axis=1)
    gap = (average / average.rolling(200).mean() - 1).to_frame()
    return _votes(gap, gap > 0.02, gap < -0.02)[0]


def regime_t(m: Market, votes: pd.Series, period) -> float:
    """Does the average return of the next 21 trading days follow the vote?"""
    ahead = (m.open.shift(-22) / m.open.shift(-1) - 1).mean(axis=1)
    ahead = ahead.loc[period[0] : period[1]].iloc[::21].dropna()
    r = np.corrcoef(votes[ahead.index], ahead)[0, 1]
    return float(r * np.sqrt((len(ahead) - 2) / (1 - r**2)))


def fetch() -> None:
    traded = {}
    for ticker in STOCKS:
        traded[ticker] = data.fetch_volume(ticker, OPEN_PERIOD[1])
        time.sleep(0.2)
    pd.DataFrame(traded).to_csv(FILE)


def scores() -> dict[str, float]:
    m = data.load().cut(OPEN_PERIOD[1])
    traded = pd.read_csv(FILE, index_col=0, parse_dates=True).reindex(m.close.index)[
        m.close.columns
    ]
    return {
        "volume": v2.t_value(v2.alone(m, volume(m, traded), OPEN_PERIOD)),
        "market regime": regime_t(m, regime(m), OPEN_PERIOD),
    }
