"""Run all tests of one period, and write the reports: BACKTEST.json, BACKTEST.md, web/data.json."""

import json
from dataclasses import replace

import numpy as np
import pandas as pd

from . import analysis, audit, chart, data, report_v3, v2, v3_open
from .analysis import Group
from .experiments import Lab, curve_numbers, numbers, sharpe
from .factors import NAMES
from .settings import DESIGNS, MAIN, OPEN_PERIOD, SEALED_PERIOD, VERSIONS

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


def between(values: list[float], digits: int = 1) -> str:
    return f"{min(values):.{digits}%} to {max(values):.{digits}%}"


def comparison_rows(result: dict, groups: list[Group]) -> list[list[str]]:
    """Version 2, buy and hold, buy and hold with the same money in stocks, and version 1."""
    names = {
        "**Version 2**": ("v2", "v2"),
        "Buy and hold": ("hold", "hold"),
        "Same money*": ("hold_same_share", "same"),
        "Version 1": ("v1", "v1"),
    }
    rows = []
    for saved, group in zip(result["new_2023_2026"], groups, strict=True):
        for name, (key, curve) in names.items():
            n = saved[key]
            rows.append(
                [
                    str(group.number),
                    name,
                    f"{n['yearly']:.1%}",
                    f"{analysis.volatility(group.equity[curve]):.1%}",
                    f"{-n['drawdown']:.1%}",
                    f"{-n['worst_month']:.1%}",
                    f"{n['sharpe']:.2f}",
                    f"{group.winners[curve]:.0%}",
                    "100%"
                    if key == "hold"
                    else f"{n.get('invested', saved['v2']['invested']):.0%}",
                ]
            )
    return rows


def summary_text(result: dict, groups: list[Group]) -> list[str]:
    """The main result of version 2, and what the lower risk cost."""
    saved = result["new_2023_2026"]
    invested = between([n["v2"]["invested"] for n in saved], 0)
    drops = [f"{audit.moved_together(group.number)[1]:.0%}" for group in groups]
    names, part = audit.best_two(groups[2])
    ours, theirs = (curve_numbers(audit.together(groups, key)) for key in ("v2", "hold"))
    better = sum(n["v2"]["sharpe"] > n["hold"]["sharpe"] for n in saved)
    head = ["Group", "", "Profit per year", "Volatility", "Worst drop", "Worst month"]
    head += ["Sharpe", "Winners**", "In stocks"]
    return [
        "",
        "# Version 2: 87 new stocks, 2023 to 2026",
        "",
        *table(head, comparison_rows(result, groups)),
        "",
        "*Buy and hold with the same share of the money in stocks as version 2. The rest is cash. "
        "We set this share again each day, without cost, so it has the same Sharpe as buy and "
        "hold. **For version 2, the trades that made a profit. For buy and hold, the stocks that "
        "rose.",
        "",
        "![The value of one dollar in each group](docs/growth.svg)",
        "",
        "**What we gave up, and what we got.** Version 2 made less profit than buy and hold. Its "
        "volatility, worst drop and worst month were smaller, in all three groups. The main reason "
        "is the size of the positions. One trade can lose about 1% of the account, and the stop is "
        f"far away, so each position is small. Only {invested} of the money was in stocks. The "
        "cash missed a strong market, and it also missed the falls.",
        "",
        "**What this does not mean.** Version 2 has a better Sharpe than buy and hold in "
        f"{better} of 3 groups, so it did not pay better for the risk that it took. Buy and hold "
        "with the same money in stocks had a smaller worst month in all three groups. So the "
        "smaller falls come mainly from small positions. We have no proof of good timing: if we "
        f"move all votes together to other dates, version 2 has a smaller worst drop than "
        f"{drops[0]}, {drops[1]} and {drops[2]} of the runs. Proof needs 95%.",
        "",
        "**All three groups together,** with equal money in each: version 2 made "
        f"{ours['yearly']:.1%} per year with a worst drop of {-ours['drawdown']:.1%} and a Sharpe "
        f"of {ours['sharpe']:.2f}. Buy and hold made {theirs['yearly']:.1%} with "
        f"{-theirs['drawdown']:.1%} and {theirs['sharpe']:.2f}.",
        "",
        "**Read the numbers with care.** The Sharpe uses a risk-free rate of 0, and cash earns "
        "nothing. All stocks still existed in December 2026, so failed companies are missing. In "
        f"group 3, two trades ({' and '.join(names)}) made {part:.0%} of the profit. The three "
        "groups have the same years, so they are not three separate proofs. "
        "[ASSUMPTIONS.md](ASSUMPTIONS.md) has all known weak points.",
    ]


WHY = {
    "strength": "Stocks that rose more than others often continue for some months",
    "calm": "Stocks with small moves often gave a better return for their risk",
    "dip": "After a large fall in one week, a price often recovers a part of it",
    "trend": "Long falls often happen below the long average, so stay out there",
    "profit growth": "Prices often need time to follow good or bad profit news",
}


def targets_text(result: dict, groups: list[Group]) -> list[str]:
    """The targets and limits of version 2 against its result."""
    saved, rules = [n["v2"] for n in result["new_2023_2026"]], v2.MAIN_V2
    stops = sum(len(analysis.stops(group.result)) for group in groups)

    def met(limit: float, name: str, digits: int) -> list[str]:
        worst = [-n[name] for n in saved]
        return [f"{w:.{digits}%}, {'met' if w <= limit else '**missed**'}" for w in worst]

    profits, months = [], []
    for n, group in zip(saved, groups, strict=True):
        average = (1 + n["yearly"]) ** (1 / 12) - 1
        word = "met" if average >= rules.month_target else "**missed**"
        profits.append(f"average {average:.2%}, {word}; reached in {n['month_hits']:.0%} of months")
        acted = sum("month" in text for _, text in group.result.events)
        months.append(f"{-n['worst_month']:.1%}; the rule acted {acted} times")
    risk, month, total = rules.risk_per_trade, rules.month_loss_limit, rules.total_loss_limit
    rows = [
        [f"Profit in one month: {rules.month_target:.0%}", *profits],
        [f"Loss on one trade: {risk:.0%} of the account", *met(risk, "worst_trade", 2)],
        [f"Loss in one month: no new buys after {month:.0%}", *months],
        [f"Total drop: sell all at {total:.0%}", *met(total, "drawdown", 1)],
    ]
    return [
        "",
        "## Results against our targets and limits",
        "",
        *table(["Target or limit", "Group 1", "Group 2", "Group 3"], rows),
        "",
        "We set the size of a trade so that the fall to the stop costs 1% of the account. The cost "
        f"of the buy and the sale comes on top. So each of the {stops} stops lost a little more "
        "than 1%.",
    ]


def factors_text(groups: list[Group]) -> list[str]:
    """Why we chose each factor, and if it helped."""
    labs = [analysis.old_stocks(), *(group.lab for group in groups)]
    own = [sharpe(lab.test().equity) for lab in labs]
    rows, always = [], []
    for k, name in enumerate(v2.CHOSEN):
        alone = [f"{analysis.factor_alone(lab, k):+.1f}" for lab in labs]
        without = [analysis.sharpe_without(lab, k) for lab in labs]
        changes = [full - less for full, less in zip(own, without, strict=True)]
        helped = [f"{change:+.2f}" for change in changes]
        if min(changes[1:]) > 0.005:
            always.append(name)
        row = [f"**{name.capitalize()}**", f"{WHY[name]}.", alone[0], ", ".join(alone[1:])]
        rows.append([*row, helped[0], ", ".join(helped[1:])])
    head = ["Factor", "Why we chose it", "Alone, old stocks", "Alone, groups 1, 2, 3"]
    head += ["Helped, old stocks", "Helped, groups 1, 2, 3"]
    return [
        "",
        "## Did each factor help?",
        "",
        "**Alone:** did stocks with a higher vote have a better next month? The number is a "
        "t-value, and about 2 is normal proof. **Helped:** the Sharpe of version 2, minus its "
        "Sharpe if this factor always votes 0. A positive number means that the factor helped. "
        "Old stocks are 2014 to 2022, and the groups are 2023 to 2026.",
        "",
        *table(head, rows),
        "",
        f"**Helped in all three groups:** {', '.join(always)}. This is only a rough sign. If one "
        "factor votes 0, fewer stocks reach +3, so the system also buys less.",
        "",
        "We chose the factors only with the scores on the old stocks. We calculated the other "
        "columns after the test, and we change no rule with them.",
    ]


def origin_text() -> list[str]:
    """Where did the gain of version 2 come from: from its factors or from its rules?"""
    rows, better = [], 0
    for period in (SEALED_PERIOD, OPEN_PERIOD):
        for number in range(1, v2.GROUPS + 1):
            found = analysis.factors_and_rules(number, period)
            cells = [f"{n['yearly']:.1%} ({n['sharpe']:.2f})" for n in found.values()]
            rows.append([f"{period[0][:4]} to {period[1][:4]}", str(number), *cells])
            if period == SEALED_PERIOD:
                better += found["old factors, new rules"]["sharpe"] > found["version 2"]["sharpe"]
    head = ["Years", "Group", "Version 1", "Factors of version 1, rules of version 2"]
    head += ["Factors of version 2, rules of version 1", "**Version 2**"]
    return [
        "",
        "## Where did the gain come from?",
        "",
        "Version 2 changed two things: one factor (profit growth in place of the filing heartbeat) "
        "and the rules (a stop that does not move, a sale at 0, smaller positions, other limits). "
        "The table shows the profit per year, with the Sharpe.",
        "",
        *table(head, rows),
        "",
        "**Answer: the gain came mainly from the rules and not from the new factor.** In 2023 to "
        "2026, the old factors with the new rules had a better Sharpe than version 2 in "
        f"{better} of 3 groups. We calculated this table after the tests, so it is not a test of "
        "its own.",
    ]


def luck_text(result: dict, groups: list[Group]) -> list[str]:
    """Is the edge real? Random dates, and other cut-offs."""
    saved = result["new_2023_2026"]
    cut_offs = list(saved[0]["cut_offs"])
    moved = [audit.moved_together(group.number) for group in groups]
    lines = [
        "",
        "## Is it luck?",
        "",
        "**Random dates.** We moved the votes to other dates, 500 times. The table shows the share "
        "of these runs that version 2 beats. Below 50% means that the typical random run was "
        "better than our system. Proof needs 95%.",
        "",
        *table(
            ["", "Group 1", "Group 2", "Group 3"],
            [
                ["Better Sharpe than", *(f"{n['beats_random']:.0%}" for n in saved)],
                ["Smaller worst drop than", *(f"{n['beats_random_drop']:.1%}" for n in saved)],
                ["All votes together: better Sharpe than", *(f"{a:.0%}" for a, _ in moved)],
                ["All votes together: smaller worst drop than", *(f"{b:.0%}" for _, b in moved)],
            ],
        ),
        "",
        "In the first two rows, each factor moves by a different time. Then fewer stocks reach +3, "
        "so these runs have less money in stocks, and that alone makes their drops smaller. In the "
        "last two rows, all five votes move together, to all possible dates. That is fairer.",
        "",
        "**Other cut-offs.** Profit per year, with the Sharpe. We chose +3 and 0 on the old "
        "stocks, before we had the new stocks.",
        "",
    ]
    rows = [
        [
            f"**{name.replace('/', ' and ')}**" if name == "+3/+0" else name.replace("/", " and "),
            *(
                f"{n['cut_offs'][name]['yearly']:.1%} ({n['cut_offs'][name]['sharpe']:.2f})"
                for n in saved
            ),
        ]
        for name in cut_offs
    ]
    lines += table(["Buy and sell at", "Group 1", "Group 2", "Group 3"], rows)
    lines += [
        "",
        "**Answer: we have no proof of an edge.** Another cut-off is better in groups 2 and 3, and "
        "we do not switch to it, because that would be a choice with knowledge of the answer.",
    ]
    return lines


def friction_text(groups: list[Group]) -> list[str]:
    """Costs, turnover, and each time that a limit acted."""
    costs = [analysis.with_costs(group) for group in groups]
    rows = [
        [f"**{cost:.2%}**" if cost == v2.MAIN_V2.cost_per_side else f"{cost:.2%}"]
        + [f"{found[cost]:.1%}" for found in costs]
        for cost in analysis.COSTS
    ]
    turnovers = ", ".join(f"{analysis.turnover(group.result):.1f}" for group in groups)
    lines = [
        "",
        "## Costs and slippage",
        "",
        "Profit per year of version 2 if each buy and each sell costs this share of its value, for "
        "commission and slippage together. The main test uses 0.10%.",
        "",
        *table(["Cost for each side", "Group 1", "Group 2", "Group 3"], rows),
        "",
        f"The system buys {turnovers} times the account in one year, so the cost of 0.10% takes "
        "about 0.5% of profit per year. All buys happened at the open of the trading day after the "
        "decision.",
        "",
        "## When the limits acted",
        "",
        "The month limit stops new buys, but it does not sell. The total limit sells all, waits "
        "21 trading days, and then counts from the new value. So the full loss can pass 20%.",
        "",
    ]
    if not all(analysis.next_day_only(group) for group in groups):
        raise RuntimeError("A buy did not wait for the next trading day.")
    events = [
        [str(group.number), f"{day:%Y-%m-%d}", text]
        for group in groups
        for day, text in group.result.events
    ]
    lines += table(["Group", "Day", "Limit"], events)
    for group in groups:
        fall = 1 - group.result.equity / group.result.equity.cummax()
        for day, text in group.result.events:
            if "total" in text:
                lines += [
                    "",
                    f"**The total limit is not a floor.** In group {group.number}, the drop was "
                    f"{fall[day]:.1%} at the close of {day:%Y-%m-%d}. The system sold all, waited, "
                    f"bought again, and reached the worst drop of {fall.max():.1%} on "
                    f"{fall.idxmax():%Y-%m-%d}.",
                ]
    lines += ["", "**Stops.** A stop is far away, so it acts only after a large fall:", ""]
    stops = [
        [
            str(group.number),
            trade["stock"],
            f"{trade['bought']:%Y-%m-%d}",
            f"{trade['sold']:%Y-%m-%d}",
            f"{trade['result']:.1%}",
            f"{trade['account']:.2%}",
        ]
        for group in groups
        for trade in analysis.stops(group.result)
    ]
    head = ["Group", "Stock", "Bought", "Stopped", "Loss of the trade", "Loss of the account"]
    return lines + table(head, stops)


def version1_comparisons(result: dict) -> list[str]:
    """Version 1 against buy and hold, the luck test, and each other version that we tried."""

    def row(name: str, n: dict) -> list[str]:
        return [name, f"{n['yearly']:.1%}", f"{-n['drawdown']:.1%}", f"{n['sharpe']:.2f}"]

    names = {"**Version 1**": "main", "Buy and hold": "hold", "Same money": "hold_same_share"}
    rows = [row(name, result[key]) for name, key in names.items()]
    rows += [row(f"Cost of {cost} on each side", n) for cost, n in result["costs"].items()]
    rows += [row(f"Design {name}", n) for name, n in result["designs"].items()]
    rows += [row(f"Buy and sell at {name}", n) for name, n in result["versions"].items()]
    luck = {"all_five": "All five", "all_five_drop": "All five, worst drop"}
    found = [
        [luck.get(name, name.capitalize()), f"{share:.0%}"]
        for name, share in result["shuffle"].items()
    ]
    return [
        *table(["", "Profit per year", "Worst drop", "Sharpe"], rows),
        "",
        "**Luck test.** The share of 500 runs with votes on random dates that version 1 beats in "
        "Sharpe. The last one is for the worst drop. Proof needs 95%.",
        "",
        *table([name for name, _ in found], [[share for _, share in found]]),
        "",
    ]


def version1_text(periods: dict) -> list[str]:
    """Profit by year and month, win rate, worst drop, and the results against the targets."""
    lines = [
        "",
        "# Version 1: the first system",
        "",
        "It failed its sealed test. All its numbers are also in `BACKTEST.json`.",
    ]
    for title, result in periods.items():
        main = result["main"]
        lines += ["", f"## {title}", "", *version1_comparisons(result)]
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
        "# Version 2: each group",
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
    lines += [
        "",
        "## The 29 old stocks",
        "",
        "We used 2014 to 2022 of these stocks to choose the factors and the cut-offs. So this is "
        "not a test. Also here, version 2 did not have a better Sharpe than buy and hold.",
        "",
    ]
    old = {"old_2014_2022": "2014 to 2022", "old_2023_2026": "2023 to 2026"}
    names = {"v2": "**Version 2**", "v1": "Version 1", "hold": "Buy and hold"}
    rows = [
        [title, *row(name, result[key][curve])]
        for key, title in old.items()
        for curve, name in names.items()
    ]
    lines += table(["Years", "", "Profit per year", "Worst drop", "Sharpe"], rows)
    beaten = [f"{result[key]['beats_random']:.0%} ({title})" for key, title in old.items()]
    return [
        *lines,
        "",
        f"**Random dates:** version 2 has a better Sharpe than only {' and '.join(beaten)} of 500 "
        "runs with votes on random dates.",
    ]


# ---- Write all files ----


def known_years() -> list[tuple[str, int, dict]]:
    """Version 3 on the three groups of version 2, in years that we already knew."""

    def version_3(group: int, period) -> dict:
        return numbers(analysis.version_3_known(group, period).test())

    return [
        (
            f"{period[0][:4]} to {period[1][:4]}",
            g,
            numbers(analysis.version_3_known(g, period).test()),
        )
        for period in (SEALED_PERIOD, OPEN_PERIOD)
        for g in range(1, v2.GROUPS + 1)
    ]


def build() -> None:
    from . import page, seal  # here, because the seal also uses this file

    def saved(file) -> dict | None:
        return json.loads(file.read_text()) if file.exists() else None

    built, sealed, second = study(OPEN_PERIOD, note="report"), saved(seal.RESULT), saved(v2.RESULT)
    groups = analysis.load_all() if second else []
    text = [
        "# Backtest report",
        "",
        "Made by `python -m fivevotes report`. All results are after costs. No real money.",
        "",
        "We made three versions. Version 3 is the last one, and its test is the main result. "
        "Versions 1 and 2 are below, with all their bad results.",
        "",
    ]
    third = report_v3.saved() if v3_open.RESULT.exists() else None
    if third:
        text += report_v3.text(known_years())
        chart.growth(ROOT / "docs" / "growth_v3.svg", report_v3.panels())
    if second:
        text += summary_text(second, groups) + targets_text(second, groups)
        text += (
            factors_text(groups) + origin_text() + luck_text(second, groups) + friction_text(groups)
        )
        text += version2_text(second)
        lines = {"Version 1": "v1", "Buy and hold": "hold", "Version 2": "v2"}
        panels = {
            f"Group {group.number}: value of $1.00": {
                name: group.equity[key] for name, key in lines.items()
            }
            for group in groups
        }
        chart.growth(ROOT / "docs" / "growth.svg", panels)
    periods = {"Built on: 2014 to 2022": built}
    if sealed:
        periods["Sealed test: 2023 to 2026"] = sealed
    text += version1_text(periods)
    (ROOT / "BACKTEST.md").write_text("\n".join(text) + "\n")
    numbers_only = {"open": built, "sealed": sealed}
    (ROOT / "BACKTEST.json").write_text(json.dumps(numbers_only, indent=1) + "\n")
    page.write(built, saved(seal.SEAL), sealed, second, groups)
