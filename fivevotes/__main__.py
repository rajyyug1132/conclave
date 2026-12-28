"""Commands: python -m fivevotes [command]

all                do every step: download, sealed tests again, reports, tests (about 20 minutes)
fetch              download prices and SEC filing dates of the 29 old stocks
test               run version 1 on 2014 to 2022, with all four designs
explain STOCK DAY  show the five values and votes, for example: explain AAPL 2008-10-10
open               run the sealed test of version 1 again
v2-factors         show the score of each of the ten factors alone, 2014 to 2022
extra-factors      the same score for volume and market regime, which we do not use
v2-open            show the saved result of version 2
v2-repeat          download the 87 new stocks and run version 2 again
audit              the known weak points of version 2 in numbers, about 1 minute
report             write BACKTEST.md, the lists of trades and the data of the page
v3-check           version 3 on the 87 stocks of version 2, in years that we already knew
v3-open            show the saved result of version 3 (the first call was the test)
v3-repeat          download the stocks of 2007 to 2013 and run version 3 again
freeze, v2-freeze, v3-freeze  used one time, before each sealed test
"""

import json
import subprocess
import sys

from . import analysis, audit, data, extra, page, report, report_v3, seal, v2, v3, v3_open
from .experiments import Lab, curve_numbers, numbers
from .factors import NAMES, all_votes
from .settings import DESIGNS, MAIN, OPEN_PERIOD, SEALED_PERIOD, STOCKS
from .values import MEASURES, measure, written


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
    """The five values and votes of one stock. The system knows nothing after this day."""
    names, rules, levels, extra_values = NAMES, MAIN, MAIN, {}
    if stock in STOCKS:
        market = data.load().cut(day)
        votes = all_votes(market, rules)
    elif group := group_of(stock, v2.open_new()["groups"]):
        names, rules, levels = v2.CHOSEN, v2.MAIN_V2, v2.MAIN_V2
        market, facts = v2.load(data.DATA / f"new{group}")
        market, facts = market.cut(day), facts[facts.date <= day]
        votes, extra_values = v2.candidates(market, facts, rules), {"facts": facts}
    elif group := group_of(stock, report_v3.saved()["groups"]):
        rules = v3.RULES
        market = report_v3.labs()[group - 1].market.cut(day)
        votes = v3.all_votes(market, v3_open.FIRST_FILING)
        extra_values = {"first_day": v3_open.FIRST_FILING}
    else:
        raise SystemExit(f"{stock} is not one of our 203 stocks.")
    values = measure(market, levels, **extra_values)
    votes = {name: int(votes[name][stock].iloc[-1]) for name in names}
    total = sum(votes.values())
    print(f"{stock} after the close on {market.close.index[-1]:%d %b %Y}")
    print(f"{total:+d} votes: {page.decision(total, rules)}")
    for name, vote in votes.items():
        rule, value = MEASURES[name], written(name, values[name][stock].iloc[-1])
        print(f"{vote:+d}  {name:14s} {value:>11s}  {rule.label}")
        print(f"{'':31s}+1: {rule.plus}. -1: {rule.minus}")
    print(f"Buy at {rules.buy_at:+d} or more, sell at {rules.sell_at} or less.")


def group_of(stock: str, groups: list[list[str]]) -> int:
    """1, 2 or 3, or 0 if the stock is in none of them."""
    return next((number for number, names in enumerate(groups, 1) if stock in names), 0)


def extra_factors() -> None:
    """Volume and market regime, see ASSUMPTIONS.md. This changes no rule."""
    extra.fetch()
    for name, score in extra.scores().items():
        print(f"{name:16s} {score:+.2f}")


def everything() -> None:
    """All steps, from the download to the reports."""
    steps = [
        ["fetch"],
        ["open"],
        ["v2-factors"],
        ["extra-factors"],
        ["v2-repeat"],
        ["v3-check"],
        ["v3-repeat"],
        ["audit"],
        ["report"],
    ]
    for step in steps:
        print(f"\n== {step[0]} ==", flush=True)
        main(step)
    print("\n== tests ==", flush=True)
    code = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=report.ROOT).returncode
    if code:
        raise SystemExit("A test failed.")
    print("\nAll steps are complete. Read BACKTEST.md first.")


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
    print("Downloading about 100 stocks. This takes some minutes.", flush=True)
    found = v2.fetch_new(SEALED_PERIOD[1])
    if found["groups"] != saved["groups"]:
        print("Skipped now, but not in the saved result:")
        for name in found["skipped"].keys() - saved["skipped"].keys():
            print(f"  {name}: {found['skipped'][name]}")
        raise SystemExit("The download gave other stocks. If a site refused a request, try again.")
    for group, old in enumerate(saved["new_2023_2026"], 1):
        market, facts = v2.load(data.DATA / f"new{group}")
        new = v2.Lab2(market, facts, v2.CHOSEN, SEALED_PERIOD, v2.MAIN_V2).test()
        show(f"group {group}: saved", old["v2"])
        show(f"group {group}: repeated", numbers(new))
        if abs(numbers(new)["yearly"] - old["v2"]["yearly"]) > 0.005:
            raise SystemExit("The repeated result is DIFFERENT from the saved result.")


def v3_check() -> None:
    """Version 3 on the groups of version 2. We knew these years, so this is not a test."""
    for period in (SEALED_PERIOD, OPEN_PERIOD):
        for number in range(1, v2.GROUPS + 1):
            result = analysis.version_3_known(number, period).test()
            show(f"{period[0][:4]} to {period[1][:4]}, group {number}", numbers(result))


def v3_show(again: bool = False) -> None:
    saved = json.loads(v3_open.RESULT.read_text()) if v3_open.RESULT.exists() else None
    result = v3_open.open_test(again)
    for number, group in enumerate(result["test"], 1):
        show(f"group {number}: version 3", group["v3"])
        show(f"group {number}: buy and hold", group["hold"])
    if again and saved:
        pairs = zip(result["test"], saved["test"], strict=True)
        gaps = [abs(new["v3"]["yearly"] - old["v3"]["yearly"]) for new, old in pairs]
        same = result["groups"] == saved["groups"] and max(gaps) < 0.005
        print(f"The result is {'the same' if same else 'DIFFERENT'}.")
        if not same:
            raise SystemExit(1)
    beaten = result["random"]["together"]["sharpe"]
    print(f"Better Sharpe than {beaten:.0%} of the runs with moved votes. Proof needs 95%.")
    print(f"Risk passed: {result['passed']['risk']}. Edge passed: {result['passed']['edge']}.")


def main(args: list[str]) -> None:
    match args:
        case ["all"]:
            everything()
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
        case ["extra-factors"]:
            extra_factors()
        case ["v2-open"]:
            v2_open()
        case ["v2-repeat"]:
            v2_repeat()
        case ["audit"]:
            audit.show()
        case ["report"]:
            report.build()
        case ["freeze"]:
            seal.freeze()
        case ["v3-check"]:
            v3_check()
        case ["v3-freeze"]:
            v3_open.freeze()
        case ["v3-open"]:
            v3_show()
        case ["v3-repeat"]:
            v3_show(again=True)
        case ["v2-freeze"]:
            v2.freeze()
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except FileNotFoundError as error:
        raise SystemExit(
            f"Missing file: {error.filename}. First download the data: "
            "python -m fivevotes fetch, then python -m fivevotes v2-repeat"
        ) from None
