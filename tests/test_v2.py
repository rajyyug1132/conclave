import numpy as np
import pandas as pd
import pytest

from fivevotes import v2
from fivevotes.v2 import alone, candidates, choose, fetch_facts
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


def _entry(start, end, value, filed, form="10-Q", report="A"):
    return {"start": start, "end": end, "val": value, "filed": filed, "form": form, "accn": report}


def test_fetch_facts_compares_two_numbers_of_the_same_report(monkeypatch):
    entries = [
        # A quarter against the same quarter one year before.
        _entry("2020-01-01", "2020-03-31", 120, "2020-05-01"),
        _entry("2019-01-01", "2019-03-31", 100, "2020-05-01"),
        # The first report of that old quarter had another number. It must not be used.
        _entry("2019-01-01", "2019-03-31", 60, "2019-05-01", report="B"),
        # Six months are not a quarter.
        _entry("2020-01-01", "2020-06-30", 500, "2020-08-01", report="C"),
        _entry("2019-01-01", "2019-06-30", 100, "2020-08-01", report="C"),
        # A full year against the year before. The last quarter in the same report is not used.
        _entry("2020-01-01", "2020-12-31", 300, "2021-02-15", "10-K", "D"),
        _entry("2019-01-01", "2019-12-31", 400, "2021-02-15", "10-K", "D"),
        _entry("2020-10-01", "2020-12-31", 999, "2021-02-15", "10-K", "D"),
        # Filed after the last day.
        _entry("2021-01-01", "2021-03-31", 200, "2021-05-01", report="E"),
        _entry("2020-01-01", "2020-03-31", 120, "2021-05-01", report="E"),
    ]
    facts = {"facts": {"us-gaap": {"NetIncomeLoss": {"units": {"USD": entries}}}}}
    monkeypatch.setattr(v2.data, "_get", lambda url: facts)
    rows = {row["date"]: row["change"] for row in fetch_facts("X", [1], "2021-03-01")}
    assert rows == {"2020-05-01": pytest.approx(0.20), "2021-02-15": pytest.approx(-0.25)}


def test_choose_takes_the_best_and_no_near_copy():
    rng, days = np.random.default_rng(3), pd.bdate_range("2020-01-01", periods=400)
    votes = {name: pd.DataFrame(rng.integers(-1, 2, (400, 6)), index=days) for name in "abcdefg"}
    votes["copy"] = votes["a"].copy()
    scores = {"a": 2.0, "copy": 1.9, "b": 1.5, "c": 1.0, "d": 0.5, "e": 0.1, "f": -0.2, "g": -3}
    period = (days[0], days[-1])
    assert choose(votes, scores, period) == ["a", "b", "c", "d", "e"]
    # A negative score is taken only if there are no five others, as the plan says.
    scores["e"] = -1.0
    assert choose(votes, scores, period) == ["a", "b", "c", "d", "f"]
