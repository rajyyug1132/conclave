"""Commands: python -m fivevotes [fetch | test | explain STOCK DAY | freeze | open | report | v2-freeze | v2-open | v2-repeat]"""
import sys

import pandas as pd

from . import data, report, seal, v2
from .experiments import Lab, curve_numbers, numbers
from .settings import DESIGNS, MAIN, OPEN_PERIOD, SEALED_PERIOD


def line(name: str, n: dict) -> str:
    text = f"{name:22s} {n['yearly']:7.1%} a year   worst drop {n['drawdown']:7.1%}   Sharpe {n['sharpe']:.2f}"
    return text + (f"   {n['trades']} trades, {n['win_rate']:.0%} won" if "trades" in n else "")


def test() -> None:
    market = data.load()
    lab = Lab(market, OPEN_PERIOD)
    main = numbers(lab.test(note="command line"))
    print(line("five votes", main), line("buy and hold", curve_numbers(lab.buy_and_hold())),
          line("hold, same share", curve_numbers(lab.buy_and_hold(main["invested"]))), sep="\n")
    for name, settings in DESIGNS.items():
        print(line(name, numbers(Lab(market, OPEN_PERIOD, settings).test())))


def explain(stock: str, day: str) -> None:
    market = data.load()
    lab = Lab(market.cut(day), OPEN_PERIOD)
    votes = [int(v) for v in lab.votes[:, -1, list(market.close.columns).index(stock)]]
    print(f"{stock} after the close on {lab.market.close.index[-1]:%d %b %Y}: {report.decision(sum(votes))}\n{report.reason(votes)}")


def v2_repeat() -> None:
    """Download the 87 new stocks again, run the frozen version 2 again, and compare with the saved result."""
    if not v2.RESULT.exists():
        raise SystemExit("Run v2-open first.")
    saved = v2.open_new()
    if v2.fetch_new(SEALED_PERIOD[1])["groups"] != saved["groups"]:
        raise SystemExit("The download gave other stocks than the saved result.")
    for g, old in enumerate(saved["new_2023_2026"], 1):
        market, facts = v2.load(data.DATA / f"new{g}")
        new = numbers(v2.Lab2(market, facts, v2.CHOSEN, SEALED_PERIOD, v2.MAIN_V2).test())
        print(line(f"group {g}: saved", old["v2"]), line(f"group {g}: repeated", new), sep="\n")


def main(args: list[str]) -> None:
    match args:
        case ["fetch"]: data.fetch(SEALED_PERIOD[1] if seal.RESULT.exists() else OPEN_PERIOD[1])
        case ["test"]: test()
        case ["explain", stock, day]: explain(stock.upper(), day)
        case ["freeze"]: seal.freeze()
        case ["open"]: print(line("sealed period", seal.open_seal()["main"]))
        case ["report"]: report.build()
        case ["v2-freeze"]: v2.freeze()
        case ["v2-open"]:
            for g, r in enumerate(v2.open_new()["new_2023_2026"], 1):
                print(line(f"group {g}: version 2", r["v2"]), line(f"group {g}: version 1", r["v1"]), line(f"group {g}: buy and hold", r["hold"]), sep="\n")
        case ["v2-repeat"]: v2_repeat()
        case _: raise SystemExit(__doc__)


main(sys.argv[1:])
