import numpy as np

from fivevotes.page import decision, pack
from fivevotes.settings import MAIN
from fivevotes.v2 import MAIN_V2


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
    for rules in (MAIN, MAIN_V2):
        buy, sell = rules.buy_at, rules.sell_at
        words = [decision(n, rules).split()[0].strip(",") for n in (buy, buy - 1, sell + 1, sell)]
        assert words == ["BUY", "STAY", "STAY", "SELL"]
