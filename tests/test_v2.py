import numpy as np
import pandas as pd

from fivevotes.v2 import alone, candidates
from tests.test_system import market  # noqa: F401


def test_time_travel_v2(market):  # noqa: F811
    rng = np.random.default_rng(5)
    facts = pd.DataFrame(
        {
            "ticker": rng.choice(market.close.columns, 1500),
            "date": rng.choice(pd.bdate_range("2011-06-01", "2017-12-29"), 1500),
            "name": rng.choice(["profit", "shares"], 1500),
            "change": rng.normal(0, 0.2, 1500),
        }
    )
    full = candidates(market, facts)
    for day in rng.choice(market.close.index[600:], 10, replace=False):
        for name, table in candidates(market.cut(day), facts[facts.date <= day]).items():
            assert table.iloc[-1].equals(full[name].loc[day]), (name, day)


def test_a_score_uses_no_price_after_the_cut(market):  # noqa: F811
    """The score looks 22 days ahead, so the data is cut first. Then these days do not exist."""
    known = market.cut(market.close.index[1000])
    votes = known.close.gt(known.close.shift(20)).astype(int)
    used = alone(known, votes, (known.close.index[300], market.close.index[-1])).index[-1]
    assert known.close.index.get_loc(used) + 22 <= 1000
