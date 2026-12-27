"""Run all tests of one period, and write the reports: BACKTEST.json, BACKTEST.md, web/data.json."""

import json
from dataclasses import replace

import numpy as np
import pandas as pd

from . import data
from .experiments import Lab, curve_numbers, numbers, sharpe
from .factors import NAMES
from .settings import DESIGNS, MAIN, OPEN_PERIOD, VERSIONS

ROOT = data.DATA.parent
WEB = ROOT / "web"
COSTS = (0.0005, 0.001, 0.002)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def plain(x):
    """Normal Python numbers with five decimals, so that JSON can hold them."""
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    if isinstance(x, np.floating | float):
        return round(float(x), 5)
    return int(x) if isinstance(x, np.integer) else x


def drawdown(equity: pd.Series) -> float:
    return curve_numbers(equity)["drawdown"]


def returns(equity: pd.Series, step: str, label: str) -> dict:
    """The return of each year (step "YE", label "%Y") or each month ("ME", "%Y-%m")."""
    last = equity.resample(step).last()
    changes = last / last.shift(1).fillna(1) - 1
    return {f"{day:{label}}": float(change) for day, change in changes.items()}


def year_returns(equity: pd.Series) -> dict:
    return returns(equity, "YE", "%Y")


# ---- Run the tests ----


def luck_tests(lab: Lab, equity: pd.Series, runs: int) -> dict:
    """The share of runs with votes on random dates that the real system beats."""

    def beats(names, measure, **seed) -> float:
        return float((measure(equity) > lab.shuffled(names, runs, measure=measure, **seed)).mean())

    alone = {name: beats([name], sharpe) for name in NAMES}
    all_five = beats(NAMES, sharpe, seed=11)
    all_five_drop = beats(NAMES, drawdown, seed=11)
    return alone | {"all_five": all_five, "all_five_drop": all_five_drop}


def study(period, note: str, shuffles: int = 500) -> dict:
    """Version 1 in one period: main run, comparisons, cut-offs, designs, costs and luck tests."""
    market = data.load()
    lab = Lab(market, period)

    def variant(name: str, **changes) -> dict:
        return numbers(lab.test(replace(MAIN, **changes), note=f"{note} {name}"))

    main = lab.test(note=f"{note} main")
    result = numbers(main)
    hold = lab.buy_and_hold()
    cut_offs = {f"{buy:+d}/{sell:+d}": (buy, sell) for buy, sell in VERSIONS}
    return plain(
        {
            "period": list(period),
            "main": result,
            "hold": curve_numbers(hold),
            "hold_same_share": curve_numbers(lab.buy_and_hold(result["invested"])),
            "years": year_returns(main.equity),
            "hold_years": year_returns(hold),
            "months": returns(main.equity, "ME", "%Y-%m"),
            "versions": {
                name: variant(f"cut-offs {name}", buy_at=buy, sell_at=sell)
                for name, (buy, sell) in cut_offs.items()
            },
            "designs": {
                name: numbers(Lab(market, period, rules).test(note=f"{note} design {name}"))
                for name, rules in DESIGNS.items()
            },
            "costs": {
                f"{cost:.2%}": variant(f"cost {cost:.2%}", cost_per_side=cost) for cost in COSTS
            },
            "shuffle": luck_tests(lab, main.equity, shuffles),
            "sold_by": pd.DataFrame(main.trades).why.value_counts().to_dict(),
            "limit_events": len(main.events),
        }
    )


# ---- Write BACKTEST.md ----


def table(head: list[str], rows: list[list[str]]) -> list[str]:
    lines = [head, ["---"] * len(head), *rows]
    return ["| " + " | ".join(cells) + " |" for cells in lines]


def target_rows(result: dict) -> list[list[str]]:
    """The targets and limits of version 1 against the result of one period."""
    main = result["main"]
    average = np.mean(list(result["months"].values()))
    drop, trade = -main["drawdown"], -main["worst_trade"]
    stopped = result["limit_events"]

    def met(ok: bool) -> str:
        return "met" if ok else "**missed**"

    return [
        [
            "Monthly profit",
            f"{MAIN.month_target:.0%}",
            f"reached in {main['month_hits']:.0%} of {main['months']} months; "
            f"average month {average:.2%}",
            met(average >= MAIN.month_target),
        ],
        [
            "Loss on one trade",
            f"{MAIN.risk_per_trade:.0%} of the account",
            f"worst {trade:.2%}",
            met(trade <= MAIN.risk_per_trade),
        ],
        [
            "Loss in one month",
            f"no new buys after {MAIN.month_loss_limit:.0%}",
            f"worst month {-main['worst_month']:.1%}; the rule stopped new buys {stopped} times",
            "",
        ],
        [
            "Total loss",
            f"sell all at {MAIN.total_loss_limit:.0%}",
            f"worst drop {drop:.1%}",
            met(drop <= MAIN.total_loss_limit),
        ],
    ]


def month_rows(result: dict) -> list[list[str]]:
    rows = []
    for year, change in result["years"].items():
        months = [f"{result['months'][f'{year}-{k:02d}']:.1%}" for k in range(1, 13)]
        rows.append([year, f"**{change:.1%}**", f"{result['hold_years'][year]:.1%}", *months])
    return rows


def version1_text(periods: dict) -> list[str]:
    """Profit by year and month, win rate, worst drop, and the results against the targets."""
    lines = [
        "# Backtest report, version 1",
        "",
        "Made by `python -m fivevotes report`. Costs are included. "
        "All numbers are also in `BACKTEST.json`.",
    ]
    for title, result in periods.items():
        main = result["main"]
        lines += ["", f"## {title}", ""]
        lines += table(["Target or limit", "Rule", "Result", ""], target_rows(result))
        lines += [
            "",
            f"{main['trades']} trades, {main['win_rate']:.0%} won. "
            f"Average win {main['average_win']:.1%}, average loss {main['average_loss']:.1%}, "
            f"average time {main['days_held']:.0f} days.",
            "",
        ]
        lines += table(["Year", "Version 1", "Buy and hold", *MONTHS], month_rows(result))
    return lines


def version2_text(result: dict) -> list[str]:
    """Version 2 on the new stocks, for each group and each period."""

    def row(name: str, n: dict) -> list[str]:
        return [name, f"{n['yearly']:.1%}", f"{-n['drawdown']:.1%}", f"{n['sharpe']:.2f}"]

    lines = [
        "",
        "# Version 2",
        "",
        "Three groups of 29 new stocks. The rules were frozen before the download.",
    ]
    titles = {"new_2023_2026": "2023 to 2026, the main result", "new_2014_2022": "2014 to 2022"}
    for key, title in titles.items():
        for number, group in enumerate(result[key], 1):
            main, years = group["v2"], group["years"]
            lines += ["", f"## Group {number}, {title}", ""]
            lines += table(
                ["", "Profit per year", "Worst drop", "Sharpe"],
                [
                    row("**Version 2**", main),
                    row("Version 1", group["v1"]),
                    row("Buy and hold", group["hold"]),
                    row("Buy and hold, same money invested", group["hold_same_share"]),
                ],
            )
            lines += [
                "",
                f"{main['trades']} trades, {main['win_rate']:.0%} won. "
                f"The 1% monthly target was reached in {main['month_hits']:.0%} of the months. "
                f"Worst trade {-main['worst_trade']:.2%} of the account. "
                f"Better Sharpe than {group['beats_random']:.0%} of 500 runs with random dates.",
                "",
            ]
            lines += table(["Year", *years], [["Version 2", *(f"{v:.1%}" for v in years.values())]])
    return lines


# ---- Write all files ----


def build() -> None:
    from . import page, seal, v2  # here, because the seal also uses this file

    def saved(file) -> dict | None:
        return json.loads(file.read_text()) if file.exists() else None

    built, sealed, second = study(OPEN_PERIOD, note="report"), saved(seal.RESULT), saved(v2.RESULT)
    periods = {"Built on: 2014 to 2022": built}
    if sealed:
        periods["Sealed test: 2023 to 2026"] = sealed
    text = version1_text(periods) + (version2_text(second) if second else [])
    (ROOT / "BACKTEST.md").write_text("\n".join(text) + "\n")
    numbers_only = {"open": built, "sealed": sealed}
    (ROOT / "BACKTEST.json").write_text(json.dumps(numbers_only, indent=1) + "\n")
    page.write(built, saved(seal.SEAL), sealed, second)
