"""Commands: python -m fivevotes [command]

fetch              download prices and SEC filing dates of the 29 old stocks
test               run version 1 on 2014 to 2022, with all four designs
explain STOCK DAY  show the five votes of version 1, for example: explain BA 2020-02-28
open               run the sealed test of version 1 again
v2-factors         show the score of each of the ten factors alone, 2014 to 2022
v2-open            show the saved result of version 2
v2-repeat          download the 87 new stocks and run version 2 again
report             write BACKTEST.md, BACKTEST.json, trades_v2.csv and web/data.json
freeze, v2-freeze  used one time, before each sealed test
"""

import sys

from . import data, page, report, seal, v2
from .experiments import Lab, curve_numbers, numbers
from .settings import DESIGNS, MAIN, OPEN_PERIOD, SEALED_PERIOD


def show(name: str, n: dict) -> None:
    text = f"{name:22s} {n['yearly']:7.1%} a year   worst drop {n['drawdown']:7.1%}"
    text += f"   Sharpe {n['sharpe']:.2f}"
    if "trades" in n:
        text += f"   {n['trades']} trades, {n['win_rate']:.0%} won"
    print(text)


def test() -> None:
    market = data.load()
    lab = Lab(market, OPEN_PERIOD)
    main = numbers(lab.test(note="command line"))
    show("version 1", main)
    show("buy and hold", curve_numbers(lab.buy_and_hold()))
    show("hold, same share", curve_numbers(lab.buy_and_hold(main["invested"])))
    for name, settings in DESIGNS.items():
        show(name, numbers(Lab(market, OPEN_PERIOD, settings).test()))


def explain(stock: str, day: str) -> None:
    market = data.load().cut(day)  # the system knows nothing after this day
    lab = Lab(market, OPEN_PERIOD, MAIN)
    votes = [int(vote) for vote in lab.votes[:, -1, market.close.columns.get_loc(stock)]]
    print(f"{stock} after the close on {market.close.index[-1]:%d %b %Y}: ", end="")
    print(page.decision(sum(votes)))
    print(page.reason(votes))


def v2_factors() -> None:
    """How the five factors of version 2 were chosen. The data stops at the end of 2022."""
    v2.fetch_old_facts()
    market, facts = v2.load(data.DATA)
    last_day = OPEN_PERIOD[1]
    market, facts = market.cut(last_day), facts[facts.date <= last_day]
    votes = v2.candidates(market, facts)
    scores = {name: v2.t_value(v2.alone(market, vote, OPEN_PERIOD)) for name, vote in votes.items()}
    chosen = v2.choose(votes, scores, OPEN_PERIOD)
    for name in sorted(scores, key=scores.get, reverse=True):
        print(f"{name:16s} {scores[name]:+.2f}{'   kept' if name in chosen else ''}")


def v2_open() -> None:
    for group, result in enumerate(v2.open_new()["new_2023_2026"], 1):
        show(f"group {group}: version 2", result["v2"])
        show(f"group {group}: version 1", result["v1"])
        show(f"group {group}: buy and hold", result["hold"])


def v2_repeat() -> None:
    """Download the 87 new stocks again, run the frozen rules, and compare with the saved result."""
    if not v2.RESULT.exists():
        raise SystemExit("Run v2-open first.")
    saved = v2.open_new()
    if v2.fetch_new(SEALED_PERIOD[1])["groups"] != saved["groups"]:
        raise SystemExit("The download gave other stocks than the saved result.")
    for group, old in enumerate(saved["new_2023_2026"], 1):
        market, facts = v2.load(data.DATA / f"new{group}")
        new = v2.Lab2(market, facts, v2.CHOSEN, SEALED_PERIOD, v2.MAIN_V2).test()
        show(f"group {group}: saved", old["v2"])
        show(f"group {group}: repeated", numbers(new))


def main(args: list[str]) -> None:
    match args:
        case ["fetch"]:
            data.fetch(SEALED_PERIOD[1] if seal.RESULT.exists() else OPEN_PERIOD[1])
        case ["test"]:
            test()
        case ["explain", stock, day]:
            explain(stock.upper(), day)
        case ["open"]:
            show("sealed period", seal.open_seal()["main"])
        case ["v2-factors"]:
            v2_factors()
        case ["v2-open"]:
            v2_open()
        case ["v2-repeat"]:
            v2_repeat()
        case ["report"]:
            report.build()
        case ["freeze"]:
            seal.freeze()
        case ["v2-freeze"]:
            v2.freeze()
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
