import numpy as np

from fivevotes.page import decision, pack, reason
from fivevotes.settings import MAIN


def test_packed_votes_can_be_read_again():
    """web/js/votes.js reads the file in the same way."""
    votes = np.random.default_rng(3).integers(-1, 2, (5, 200))
    text = pack(votes)
    for day in range(200):
        code, found = ord(text[day * 2]) - 35, []
        for _ in range(4):
            found.append(code % 3 - 1)
            code //= 3
        assert [*found, int(text[day * 2 + 1]) - 1] == votes[:, day].tolist()


def test_decision_follows_the_total():
    buy, sell = MAIN.buy_at, MAIN.sell_at
    assert [decision(n) for n in (buy, buy - 1)] == ["BUY", "STAY OUT"]
    assert [decision(n) for n in (sell + 1, sell)] == ["STAY OUT", "SELL"]


def test_reason_names_both_sides():
    text = reason([1, 0, 0, -1, 0])
    assert text.startswith("+0 votes. For: price is above") and "Against: price moves are" in text
