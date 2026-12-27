"""These tests use made-up prices, so they run without a download."""

import numpy as np
import pandas as pd
import pytest

from fivevotes.backtest import run
from fivevotes.data import Market
from fivevotes.experiments import Lab
from fivevotes.factors import all_votes
from fivevotes.settings import DESIGNS, STOCKS, Settings

PERIOD = ("2014-01-02", "2017-12-29")


@pytest.fixture(scope="module")
def market() -> Market:
    rng, days = np.random.default_rng(1), pd.bdate_range("2012-01-02", "2017-12-29")
    names = list(STOCKS)
    close = pd.DataFrame(
        100 * np.exp(np.cumsum(rng.normal(0.0003, 0.015, (len(days), len(names))), axis=0)),
        days,
        names,
    )
    opened = close.shift(1).fillna(100) * (1 + rng.normal(0, 0.004, close.shape))
    top, bottom = np.maximum(opened, close), np.minimum(opened, close)
    filings = pd.DataFrame(
        {
            "ticker": rng.choice(names, 2500),
            "date": rng.choice(pd.bdate_range("2011-06-01", "2017-12-29"), 2500),
            "items": rng.choice(["2.02,9.01", "8.01,9.01", "5.02", "5.07", "2.06"], 2500),
        }
    )
    return Market(opened, top * 1.004, bottom * 0.996, close, filings)


@pytest.mark.parametrize("settings", DESIGNS.values(), ids=DESIGNS)
def test_time_travel(market, settings):
    """Votes on a day must be the same if the future does not exist yet."""
    full = all_votes(market, settings)
    for day in np.random.default_rng(2).choice(market.close.index[600:], 15, replace=False):
        for name, table in all_votes(market.cut(day), settings).items():
            assert table.iloc[-1].equals(full[name].loc[day]), (name, day)


def test_money_adds_up(market):
    result = Lab(market, PERIOD).test()
    assert len(result.trades) > 50
    assert sum(t["profit"] for t in result.trades) == pytest.approx(
        result.equity.iloc[-1] - 1, abs=1e-9
    )


def test_never_borrows_and_respects_sizes(market):
    result = Lab(market, PERIOD).test()
    assert result.invested.max() <= 1 + 1e-9
    trades = pd.DataFrame(result.trades)
    for day in market.close.loc[PERIOD[0] : PERIOD[1]].index[::20]:
        assert ((trades.bought <= day) & (trades.sold > day)).sum() <= Settings().max_positions


def _one_stock(prices):
    days = pd.bdate_range("2020-01-01", periods=len(prices))
    opened, high, low, close = (
        pd.DataFrame({"A": [p[k] for p in prices]}, days, dtype=float) for k in range(4)
    )
    return Market(opened, high, low, close, pd.DataFrame(columns=["ticker", "date", "items"])), days


def test_trade_at_next_open_with_cost_and_gap_stop():
    """Vote on day 0, buy at the open of day 1. On day 3 the price jumps below the stop."""
    m, days = _one_stock(
        [
            (100, 101, 99, 100),
            (102, 103, 101, 102),
            (102, 103, 101, 102),
            (80, 81, 79, 80),
            (80, 81, 79, 80),
        ]
    )
    score = np.array([[3], [0], [0], [0], [0]])
    s = Settings(buy_at=3, max_position=0.15, risk_per_trade=0.01, stop_in_atr=3)
    result = run(m, score, np.ones((5, 1)), np.full((5, 1), 2.0), s, (days[0], days[-1]))
    (trade,) = result.trades
    assert (trade["bought"], trade["buy_price"]) == (days[1], 102)
    assert (trade["sold"], trade["sell_price"], trade["why"]) == (days[3], 80, "stop")
    # 1% risk with a stop 6 dollars away is 17% of the account, so the 15% limit holds.
    value = min(0.01 * 102 / 6, 0.15)
    expected = value / 102 * (80 * 0.999 - 102 * 1.001)
    assert result.equity.iloc[-1] == pytest.approx(1 + expected)


def _run_all_in(m, days, score, **limits):
    """One stock with the full account in it, so that a price fall reaches the limits."""
    s = Settings(max_position=1.0, risk_per_trade=1.0, stop_in_atr=50, wait_days=100, **limits)
    ones = np.ones((len(days), 1))
    return run(m, np.array(score).reshape(-1, 1), ones, ones, s, (days[0], days[-1]))


def test_total_loss_limit_sells_all():
    m, days = _one_stock([(100 - 4 * i, 101 - 4 * i, 99 - 4 * i, 100 - 4 * i) for i in range(12)])
    result = _run_all_in(m, days, [5] * 12, month_loss_limit=1)
    assert [t["why"] for t in result.trades] == ["total loss limit"]
    assert result.invested.iloc[-1] == 0


def test_month_loss_limit_stops_new_buys_until_the_next_month():
    """Buy, lose 10%, and sell by vote. The buy votes after that must wait for February."""
    m, days = _one_stock([(100, 100, 100, 100)] * 2 + [(90, 90, 90, 90)] * 28)
    score = [5, 5, -5] + [5] * 27
    result = _run_all_in(m, days, score, month_loss_limit=0.05, total_loss_limit=1)
    first, second = (t["bought"] for t in result.trades)
    assert first == days[1] and [day for day, _ in result.events] == [days[2]]
    assert (second.month, second) == (
        2,
        days[days.month == 2][1],
    )  # decided on 3 Feb, bought next day
    free = _run_all_in(m, days, score, month_loss_limit=1, total_loss_limit=1)
    assert free.trades[1]["bought"] == days[4]  # without the limit, it buys at once


def test_total_loss_limit_starts_again_after_the_wait():
    """A known weak point, see ASSUMPTIONS.md: the limit is not a floor for the full loss."""
    prices = [100 * 0.97**i for i in range(80)]
    m, days = _one_stock([(p, p, p, p) for p in prices])
    s = Settings(
        max_position=1.0, risk_per_trade=1.0, stop_in_atr=50, month_loss_limit=1, wait_days=5
    )
    ones = np.ones((80, 1))
    result = run(m, 5 * ones, ones, ones, s, (days[0], days[-1]))
    assert len(result.events) > 1
    assert result.equity.iloc[-1] < 1 - 2 * s.total_loss_limit


def test_the_size_limit_acts_only_at_the_buy():
    """A known weak point: a stock that rises can become larger than the limit."""
    m, days = _one_stock([(p, p, p, p) for p in (100, 100, 200, 400)])
    s, ones = Settings(max_position=0.10, risk_per_trade=1.0, stop_moves_up=False), np.ones((4, 1))
    result = run(m, 5 * ones, ones, ones, s, (days[0], days[-1]))
    assert result.invested.iloc[1] == pytest.approx(0.10, abs=0.001)
    assert result.invested.iloc[3] > 0.25
