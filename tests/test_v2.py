import numpy as np
import pandas as pd

from fivevotes.v2 import candidates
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
