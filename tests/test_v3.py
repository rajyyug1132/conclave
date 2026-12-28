"""Each new rule of version 3, on small made-up markets."""

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from fivevotes.data import Market
from fivevotes.factors import heartbeat
from fivevotes.settings import Settings
from fivevotes.v3 import RULES, Lab3, buy_size, run, smaller_positions
from fivevotes.v3 import heartbeat as heartbeat_v3
from fivevotes.v3_open import name_in_2006, same_company
from tests.second_simulator import simulate_lab
from tests.test_system import market  # noqa: F401


def play(closes: dict[str, list[float]], votes, sectors=None, ranges=0.5, low=None, **change):
    """Each day has one price, so the open, the close and the lowest price are equal."""
    names = list(closes)
    days = pd.bdate_range("2020-01-01", periods=len(closes[names[0]]))
    table = pd.DataFrame(closes, index=days, dtype=float)
    lows = table if low is None else pd.DataFrame(low, index=days, dtype=float)
    m = Market(table, table, lows, table, pd.DataFrame())
    votes = np.array(votes) if np.ndim(votes) else np.full(table.shape, votes)
    rules = replace(RULES, **change)
    rank = np.tile(np.arange(len(names))[::-1] / len(names), (len(days), 1))
    size = np.full(table.shape, float(ranges))
    sectors = sectors or [str(i) for i in range(len(names))]
    return run(m, votes, rank, size, sectors, rules, (days[0], days[-1])), days


def test_a_stop_loses_one_percent_with_both_costs():
    result, _ = play({"A": [100, 100, 100]}, 5, ranges=2, low={"A": [100, 100, 80]})
    (trade, *_) = result.trades
    assert (trade["why"], trade["sell_price"]) == ("stop", 84)
    assert trade["account"] == pytest.approx(-0.01)


def test_the_size_is_at_most_ten_percent_and_half_after_a_large_loss():
    assert buy_size(100, 99, 1.0, False, RULES) == pytest.approx(0.10)
    wide = buy_size(100, 60, 1.0, False, RULES)
    assert wide * (100 * 1.001 - 60 * 0.999) / 100 == pytest.approx(0.01)
    assert buy_size(100, 60, 1.0, True, RULES) == pytest.approx(wide / 2)


def test_a_stock_above_twelve_percent_goes_back_to_ten_at_the_next_open():
    result, days = play({"A": [100, 100, 130, 130, 130]}, 5)
    invested = result.invested
    assert invested[days[1]] == pytest.approx(0.10, abs=0.001)
    assert invested[days[2]] > 0.12  # known at this close
    assert invested[days[3]] == pytest.approx(0.10, abs=0.001)
    assert result.trades[0]["parts"] == 1


def test_a_sector_gets_at_most_25_percent_at_a_buy():
    same = {name: [100.0] * 3 for name in "ABCD"}
    result, days = play(same, 5, sectors=["1", "1", "1", "1"])
    assert result.invested[days[1]] == pytest.approx(0.25, abs=0.001)
    assert len(result.trades) == 3  # 10%, 10% and 5%
    result, days = play(same, 5, sectors=["1", "1", "2", "2"])
    assert result.invested[days[1]] == pytest.approx(0.40, abs=0.001)


def test_a_sector_above_30_percent_goes_back_to_25():
    account = 1.0
    values = {0: 0.11, 1: 0.11, 2: 0.10, 3: 0.11}
    keep = smaller_positions(values, ["1", "1", "1", "2"], account, RULES)
    assert set(keep) == {0, 1, 2}
    assert sum(values[i] * keep[i] for i in keep) == pytest.approx(0.25)
    # First the stock limit, then the sector limit: 0.10 + 0.11 + 0.08 is below 30%.
    values = {0: 0.20, 1: 0.11, 2: 0.08}
    assert smaller_positions(values, ["1"] * 3, account, RULES) == {0: pytest.approx(0.5)}


def test_after_a_month_loss_of_five_percent_no_new_buys_until_the_next_month():
    closes = {name: [100.0] * 30 for name in "ABCDEF"}
    votes = np.zeros((30, 6), int)
    votes[0, :5] = 5
    votes[1:, :] = 5
    for name in "ABCDE":
        closes[name][2:] = [88.0] * 28
    votes[:3, 5] = 0
    result, days = play(closes, votes)
    assert [text[:5] for _, text in result.events][0] == "month"
    bought = next(t["bought"] for t in result.trades if t["stock"] == "F")
    assert bought == days[days.month == 2][1]  # decided at the first close of February


def test_ten_percent_below_the_highest_value_new_buys_are_half_size():
    closes = {name: [100.0] * 6 for name in "ABCDEFGHIJK"}
    for name in "ABCDEFGHIJ":
        closes[name][2:] = [89.0] * 4
    votes = np.full((6, 11), 1)
    votes[0, :10], votes[2, 10] = 5, 5
    result, days = play(closes, votes, month_loss=1)
    assert [text[:9] for _, text in result.events] == ["half size"]
    new = next(t for t in result.trades if t["stock"] == "K")
    assert new["bought"] == days[3]
    assert new["profit"] / new["result"] == pytest.approx(0.05 * result.equity[days[2]])


def test_twenty_percent_below_the_highest_value_it_sells_all_and_never_comes_back():
    falling = [100.0, 100.0] + [100 * 0.93**i for i in range(1, 6)] + [500.0] * 60
    closes = dict.fromkeys("ABCDEFGHIJ", falling)
    result, days = play(closes, 5, ranges=50, risk=1, month_loss=1, stop_ranges=8)
    (day,) = [day for day, text in result.events if "total" in text]
    assert result.equity[day] <= 0.8
    after = days[days.get_loc(day) + 1]
    assert (result.invested[after:] == 0).all()
    assert all(t["why"] == "total loss limit" for t in result.trades)


def test_equal_votes_are_ordered_by_strength():
    result, _ = play({name: [100.0] * 3 for name in "ABC"}, 3, stocks=2)
    assert sorted(t["stock"] for t in result.trades) == ["A", "B"]  # A has the highest rank
    votes = np.full((3, 3), 3)
    votes[:, 2] = 4
    result, _ = play({name: [100.0] * 3 for name in "ABC"}, votes, stocks=2)
    assert sorted(t["stock"] for t in result.trades) == ["A", "C"]


def test_the_heartbeat_is_the_heartbeat_of_version_1(market):  # noqa: F811
    old = heartbeat(market, Settings())
    pd.testing.assert_frame_equal(heartbeat_v3(market, "2011-06-01"), old, check_dtype=False)


def _lab(m: Market, sectors: int = 3) -> Lab3:
    names = {name: str(i % sectors) for i, name in enumerate(m.close.columns)}
    return Lab3(m, names, ("2014-01-02", "2017-12-29"), "2011-06-01")


def test_version_3_knows_no_future(market):  # noqa: F811
    full = _lab(market).test().equity
    for day in market.close.index[[900, 1100, 1300]]:
        cut = _lab(market.cut(day)).test().equity
        assert np.allclose(cut.iloc[:-1], full[: cut.index[-2]], atol=1e-12)


def _wild(m: Market, seed: int) -> Market:
    """Large rises and one crash, so that all limits act."""
    rng = np.random.default_rng(seed)
    days, stocks = m.close.shape
    rise = rng.uniform(-0.001, 0.012, stocks)  # some stocks grow much faster than others
    drift = np.where(np.arange(days)[:, None] < days * 0.8, rise, -0.03)
    steps = np.exp(np.cumsum(drift + rng.normal(0, 0.02, (days, stocks)), axis=0))
    factor = pd.DataFrame(steps, index=m.close.index, columns=m.close.columns)
    return Market(m.open * factor, m.high * factor, m.low * factor, m.close * factor, m.filings)


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_a_second_simulator_gives_the_same_value_on_each_day(market, seed):  # noqa: F811
    lab = _lab(_wild(market, seed))
    rng = np.random.default_rng(seed)
    factor, days, stocks = lab.votes.shape
    # The votes stay for 40 days, so that positions have time to grow.
    slow = rng.choice([-1, 0, 1], (factor, days // 40 + 1, stocks), p=[0.1, 0.2, 0.7])
    lab.votes = np.repeat(slow, 40, axis=1)[:, :days]
    result = lab.test()
    events = {text.split(":")[0] for _, text in result.events}
    assert {"month loss limit", "half size starts", "total loss limit"} <= events
    assert sum(trade["parts"] for trade in result.trades) > 0
    assert np.allclose(simulate_lab(lab), result.equity, atol=1e-10, rtol=0)


def test_a_ticker_of_another_company_is_found():
    assert same_company("ARCHER DANIELS MIDLAND CO", "Archer Daniels Midland")
    assert same_company("GRAINGER W W INC", "W. W. Grainger")
    assert same_company("GAP INC", "The Gap")
    assert not same_company("ACE LTD", "Chubb Corp.")
    names = [{"name": "ACE LTD", "from": "1995-01-01T00:00", "to": "2016-01-14T00:00"}]
    assert name_in_2006({"name": "Chubb Ltd", "formerNames": names}) == "ACE LTD"


@pytest.mark.parametrize(
    ("fall", "expected"),
    [
        (0.047, []),
        (0.053, ["month"]),
        (0.097, ["month"]),
        (0.103, ["month", "half "]),
        (0.197, ["month", "half "]),
        (0.203, ["month", "half ", "total"]),
    ],
)
def test_each_limit_acts_at_its_own_level(fall, expected):
    """Nine stocks of 10% each, 90% of the account. Their prices fall so that it loses `fall`."""
    price = 100 * (1 - fall / 0.9)
    votes = np.full((4, 9), 1)
    votes[0] = 5
    closes = {name: [100, 100, price, price] for name in "ABCDEFGHI"}
    result, days = play(closes, votes, cost=0)
    assert result.equity[days[2]] == pytest.approx(1 - fall)
    assert [text[:5] for _, text in result.events] == expected
