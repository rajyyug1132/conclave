"""The value that we show must be the value that made the vote."""

import numpy as np
import pandas as pd
import pytest

from fivevotes import v3
from fivevotes.factors import all_votes
from fivevotes.settings import Settings
from fivevotes.v2 import BASE, candidates
from fivevotes.values import MEASURES, measure, votes_from, written
from tests.test_system import market  # noqa: F401


@pytest.fixture(scope="module")
def facts(market):  # noqa: F811
    rng, days = np.random.default_rng(5), pd.bdate_range("2011-06-01", "2017-12-29")
    return pd.DataFrame(
        {
            "ticker": rng.choice(market.close.columns, 1500),
            "date": rng.choice(days, 1500),
            "name": "profit",
            "change": rng.normal(0, 0.2, 1500),
        }
    )


def test_values_give_the_votes_of_version_1(market):  # noqa: F811
    frozen = all_votes(market, Settings())
    values = measure(market, Settings())
    for name, votes in frozen.items():
        assert votes_from(name, values[name], market, Settings()).equals(votes), name


def test_values_give_the_votes_of_version_2(market, facts):  # noqa: F811
    votes = candidates(market, facts)["profit growth"]
    value = measure(market, BASE, facts)["profit growth"]
    assert votes_from("profit growth", value, market, BASE).equals(votes)
    assert set(np.unique(votes)) == {-1, 0, 1}


def test_values_give_the_votes_of_version_3(market):  # noqa: F811
    """Version 3 counts the SEC reports from another first day."""
    first_day, levels = "2012-01-02", Settings()
    values = measure(market, levels, first_day=first_day)
    for name, votes in v3.all_votes(market, first_day).items():
        found = votes_from(name, values[name], market, levels, first_day)
        assert np.array_equal(found.to_numpy(), votes.to_numpy()), name


def test_values_know_no_future(market, facts):  # noqa: F811
    full = measure(market, BASE, facts)
    for day in market.close.index[[700, 1000, 1300]]:
        for name, table in measure(market.cut(day), BASE, facts[facts.date <= day]).items():
            pd.testing.assert_series_equal(table.iloc[-1], full[name].loc[day], obj=name)


def test_every_value_can_be_written():
    texts = {name: written(name, 0.0425) for name in MEASURES}
    assert texts["trend"] == "+4.25%" and texts["calm"] == "0.04 times"
    assert written("trend", np.nan) == "no data" and written("profit growth", 50) == "+999% or more"


def test_rulers_of_the_page_show_the_frozen_levels(market):  # noqa: F811
    """Just outside the two levels of the ruler, the vote is -1 and +1. Between them, it is 0."""
    for name, measure_ in MEASURES.items():
        if name == "heartbeat":  # its level for -1 also needs the normal rate of the company
            continue
        left, against, good, right = measure_.ruler
        tiny = (right - left) * 1e-6
        for value, vote in ((against - tiny, -1), ((against + good) / 2, 0), (good + tiny, 1)):
            table = pd.DataFrame(value, index=market.close.index, columns=market.close.columns)
            assert (votes_from(name, table, market, Settings()) == vote).all(axis=None), name
