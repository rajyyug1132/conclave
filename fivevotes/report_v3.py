"""The part of BACKTEST.md about version 3, and its numbers for the demo page.

Everything here is calculated after the one test. Nothing changes a rule.
"""

import json
from collections import Counter
from functools import cache

import numpy as np
import pandas as pd

from . import v2, v3_open
from .analysis import volatility
from .backtest import Result
from .experiments import curve_numbers, numbers, sharpe
from .v3 import RULES, Lab3, buy_size

NAMES = ["trend", "strength", "dip", "calm", "heartbeat"]
CRASH = ("2007-10-09", "2009-03-09")  # the highest and the lowest close of the S&P 500 index
LIMITS_OFF = {
    "Half size after a 10% loss": {"half_size_loss": 9},
    "At most 25% in one sector at a buy, back to 25% above 30%": {
        "sector_buy": 9,
        "sector_high": 9,
    },
    "One stock back to 10% above 12%": {"stock_high": 9},
    "No new buys after a 5% loss in a month": {"month_loss": 9},
    "Sell all and stay out after a 20% loss": {"total_loss": 9},
}


def saved() -> dict:
    return json.loads(v3_open.RESULT.read_text())


@cache
def labs() -> list[Lab3]:
    """The three groups of the test. This needs the data of v3-repeat."""
    result = saved()
    return [v3_open.load(names, result["sic"]) for names in result["groups"]]


@cache
def curves(number: int) -> dict[str, pd.Series]:
    """The value of one dollar in one group (0, 1 or 2)."""
    lab, share = labs()[number], saved()["test"][number]["v3"]["invested"]
    return {
        "v3": lab.test().equity,
        "v2_rules": v3_open.with_v2_rules(lab).equity,
        "hold": v3_open.buy_and_hold(lab),
        "same": v3_open.buy_and_hold(lab, share),
    }


def together(name: str) -> pd.Series:
    return sum(curves(g)[name] for g in range(3)) / 3


def held_values(lab: Lab3, result: Result) -> pd.DataFrame:
    """The value of each position at each close. It works only without partial sales."""
    if any(trade["parts"] for trade in result.trades):
        raise RuntimeError("A part of a position was sold, so this simple count is wrong.")
    close = lab.market.close
    table = pd.DataFrame(0.0, index=result.equity.index, columns=close.columns)
    for trade in result.trades:
        days = table.index[(table.index >= trade["bought"]) & (table.index < trade["sold"])]
        shares = trade["profit"] / trade["result"] / trade["buy_price"]
        table.loc[days, trade["stock"]] = shares * close.loc[days, trade["stock"]]
    return table


def sector_shares(lab: Lab3, values: pd.DataFrame) -> pd.DataFrame:
    sectors = dict(zip(lab.market.close.columns, lab.sectors, strict=True))
    return values.T.groupby(sectors).sum().T


def fall_in_crash(equity: pd.Series) -> float:
    return float(1 - equity[CRASH[1]] / equity[CRASH[0]])


def without_a_limit(change: dict) -> list[dict]:
    return [numbers(lab.test(**change)) for lab in labs()]


def helped(k: int) -> list[float]:
    """The Sharpe of version 3, minus its Sharpe if factor k always votes 0."""
    found = []
    for lab in labs():
        votes = lab.votes.copy()
        votes[k] = 0
        found.append(sharpe(lab.test().equity) - sharpe(lab.test(votes=votes).equity))
    return found


def monthly_scores(lab: Lab3, k: int) -> pd.Series:
    """Each month: did stocks with a higher vote of factor k have a better next month?"""
    close = lab.market.close
    votes = pd.DataFrame(lab.votes[k], index=close.index, columns=close.columns)
    return v2.alone(lab.market, votes, lab.period)


def bad_years_of_strength() -> list[int]:
    """The years with a negative average score in all three groups."""
    scores = [monthly_scores(lab, NAMES.index("strength")) for lab in labs()]
    years = pd.DataFrame([x.groupby(x.index.year).mean() for x in scores])
    bad = [int(year) for year in years if (years[year] < 0).all()]
    if bad != list(range(bad[0], bad[-1] + 1)):
        raise RuntimeError(f"The bad years are not one period, so change the text: {bad}")
    return bad


def alone(k: int) -> list[float]:
    """The score of one factor, as in V2_PLAN.md: does a higher vote mean a higher next month?"""
    return [v2.t_value(monthly_scores(lab, k)) for lab in labs()]


# ---- Why a stock with a buy vote was not bought ----

NO_BUY = {
    "m": "The loss limit of the month stopped all new buys.",
    "o": "The system was out of the market after the total loss limit.",
    "f": "All 12 places were in use, or went to stocks with more votes.",
    "s": "The sector already had almost 25% of the account.",
    "v": "The price moves so much that the position was too small: at most 1% of the account.",
    "e": "The test ended on this day.",
}


def no_buys(lab: Lab3) -> dict[str, dict[int, str]]:
    """For each stock: the day number and one letter of NO_BUY.

    The simulation does not save this, so we find it again from the trades and the limits.
    A case without a clear reason stops the report.
    """
    result = lab.test()
    days, names = result.equity.index, list(lab.market.close.columns)
    values = held_values(lab, result).to_numpy()
    total = lab.votes.sum(axis=0)[lab.window]
    account = result.equity.to_numpy()
    sectors = np.array(lab.sectors)
    months = days.to_period("M")
    blocked, half = np.zeros(len(days), bool), np.zeros(len(days), bool)
    open_ = lab.market.open.to_numpy()[lab.window]
    ranges = lab.ranges[lab.window]
    for day, text in result.events:
        t = days.get_loc(day)
        if "month" in text:
            blocked[t:] |= months[t:] == months[t]
        if "half size" in text:
            half[t:] = "starts" in text
        if "total" in text:
            raise RuntimeError("The total loss limit acted, so add this case here.")
    bought = {(days.get_loc(trade["signal"]), trade["stock"]) for trade in result.trades}
    sizes = {
        (days.get_loc(t["signal"]), t["stock"]): t["profit"] / t["result"] for t in result.trades
    }
    found: dict[str, dict[int, str]] = {name: {} for name in names}
    for t in range(len(days)):
        held = values[t] > 0
        missed = np.flatnonzero((total[t] >= RULES.buy_at) & ~held)
        missed = [i for i in missed if (t, names[i]) not in bought]
        if not missed:
            continue
        stay = held & (total[t] > RULES.sell_at)
        new = [i for i in range(len(names)) if (t, names[i]) in bought]
        for i in missed:
            in_sector = values[t][stay & (sectors == sectors[i])].sum()
            in_sector += sum(sizes[t, names[j]] for j in new if sectors[j] == sectors[i])
            if t == len(days) - 1:
                letter = "e"
            elif blocked[t]:
                letter = "m"
            elif stay.sum() + len(new) >= RULES.stocks:
                letter = "f"
            elif RULES.sector_buy * account[t] - in_sector <= RULES.smallest * account[t] * 1.001:
                letter = "s"
            else:
                price = open_[t + 1, i]
                stop = max(0.0, price - RULES.stop_ranges * ranges[t, i])
                size = buy_size(price, stop, account[t], half[t], RULES)
                if size > RULES.smallest * account[t]:
                    raise RuntimeError(f"No reason found: {names[i]} on {days[t]:%Y-%m-%d}")
                letter = "v"
            found[names[i]][t] = letter
    return found


# ---- Text for BACKTEST.md ----

# For each factor: why we chose it, and one source. We read the summary of each paper, and not the
# full paper. We looked for the sources after the factors were chosen.
SOURCES = {
    "trend": (
        "Stay out of long falls",
        "Rules with a moving average on the Dow Jones index, 1897 to 1986: after a buy signal, "
        "returns were higher and calmer than after a sell signal",
        "Brock, Lakonishok and LeBaron, 1992",
        "https://econpapers.repec.org/RePEc:bla:jfinan:v:47:y:1992:i:5:p:1731-64",
    ),
    "strength": (
        "Stocks that rose more than others often continue for some months",
        "Buying the past winners and selling the past losers made a profit over the next 3 to 12 "
        "months",
        "Jegadeesh and Titman, 1993",
        "https://econpapers.repec.org/RePEc:bla:jfinan:v:48:y:1993:i:1:p:65-91",
    ),
    "dip": (
        "After a large fall in one week, a price often recovers a part of it",
        "The winners and losers of one week often turned around in the next week",
        "Lehmann, 1990",
        "https://www.nber.org/papers/w2533",
    ),
    "calm": (
        "Take less risk when prices move more than normal",
        "Portfolios that take less risk when prices move a lot had a better Sharpe",
        "Moreira and Muir, 2017",
        "https://www.nber.org/papers/w22208",
    ),
    "heartbeat": (
        "Many unplanned reports can be a warning",
        "Companies that file 8-K reports more often had lower returns later",
        "Zhao, 2017",
        "https://econpapers.repec.org/RePEc:inm:ormnsc:v:63:y:2017:i:5:p:1382-1404",
    ),
}
LABELS = {
    "v3": "**Version 3**",
    "v2_rules": "Same factors, rules of version 2",
    "hold": "Buy and hold",
    "same": "Same money*",
}


def _table(head: list[str], rows: list[list[str]]) -> list[str]:
    return [f"| {' | '.join(cells)} |" for cells in (head, ["---"] * len(head), *rows)]


def result_row(first: str, name: str, equity: pd.Series, invested: float | None) -> list[str]:
    n = curve_numbers(equity)
    return [
        first,
        LABELS[name],
        f"{n['yearly']:.1%}",
        f"{volatility(equity):.1%}",
        f"{-n['drawdown']:.1%}",
        f"{-n['worst_month']:.1%}",
        f"{fall_in_crash(equity):.1%}",
        f"{n['sharpe']:.2f}",
        "" if invested is None else f"{invested:.0%}",
    ]


def buys_at_the_next_open() -> int:
    """The number of buys. Each one must be at the open of the trading day after the decision."""
    count = 0
    for lab in labs():
        opens, days = lab.market.open, lab.market.close.index
        for trade in lab.test().trades:
            next_day = days[days.get_loc(trade["signal"]) + 1]
            if (trade["bought"], trade["buy_price"]) != (
                next_day,
                opens.at[next_day, trade["stock"]],
            ):
                raise RuntimeError(f"Not at the next open: {trade}")
            count += 1
    return count


def holdings() -> dict[str, dict[str, float]]:
    """For each year: stocks held, size of a buy and money in stocks, average of the groups."""
    found: dict[str, list[dict]] = {}
    for lab in labs():
        result = lab.test()
        count = (held_values(lab, result) > 0).sum(axis=1)
        buys = pd.Series(
            [trade["account"] / trade["result"] for trade in result.trades],
            [trade["bought"] for trade in result.trades],
        )
        for year in saved()["test"][0]["years"]:
            row = {
                "stocks": count[count.index.year == int(year)].mean(),
                "size": buys[buys.index.year == int(year)].mean(),
                "invested": result.invested[result.invested.index.year == int(year)].mean(),
            }
            found.setdefault(year, []).append(row)
    return {
        year: {key: float(np.mean([row[key] for row in rows])) for key in rows[0]}
        for year, rows in found.items()
    }


def span(name: str, year: str) -> str:
    """The lowest and the highest result of the three groups in one year."""
    found = [year_changes(curves(g)[name])[year] for g in range(3)]
    return f"{min(found):.0%} to {max(found):.0%}"


def main_text() -> list[str]:
    result = saved()
    rows = []
    for g, group in enumerate(result["test"]):
        share = {"v3": group["v3"]["invested"], "v2_rules": group["v2_rules"]["invested"]}
        share |= {"hold": 1.0, "same": group["v3"]["invested"]}
        for name in LABELS:
            rows.append(result_row(str(g + 1), name, curves(g)[name], share[name]))
    rows += [result_row("All", name, together(name), None) for name in LABELS]
    head = ["Group", "", "Profit per year", "Volatility", "Worst drop", "Worst month"]
    head += ["Fall in the crash**", "Sharpe", "In stocks"]
    beaten = result["random"]["together"]["sharpe"]
    ours, old, hold = (curve_numbers(together(name)) for name in ("v3", "v2_rules", "hold"))
    before, crash = (holdings()[year] for year in ("2007", "2009"))
    return [
        "## Main result: version 3, tested one time on 2007 to 2013",
        "",
        f"**Edge did not pass.** Version 3 has a better Sharpe than {beaten:.0%} of the runs with "
        "moved votes. Proof needs 95%. So we have no proof that the votes can predict prices.",
        "",
        "**Risk passed.** The worst drop was below 20% in all three groups, also in the crash of "
        "2008.",
        "",
        *_table(head, rows),
        "",
        "*Buy and hold with the same share of the money in stocks as version 3. **From the highest "
        "close of the S&P 500 index on 9 October 2007 to its lowest close on 9 March 2009.",
        "",
        "![The value of one dollar in each group, 2007 to 2013](docs/growth_v3.svg)",
        "",
        f"**What we got, and what it cost.** With equal money in the three groups, version 3 fell "
        f"{-ours['drawdown']:.0%} at worst, and buy and hold fell {-hold['drawdown']:.0%}. But it "
        f"made {ours['yearly']:.1%} per year, and buy and hold made {hold['yearly']:.1%}.",
        "",
        f"**It missed the recovery.** In 2009, buy and hold made {span('hold', '2009')}, and "
        f"version 3 made {span('v3', '2009')}. It held about {crash['stocks']:.0f} stocks on each "
        f"day of 2009, but a new position was only {crash['size']:.0%} of the account "
        f"({before['size']:.0%} in 2007). Prices moved a lot, so a fixed risk of 1% gave small "
        f"positions, and half size made them smaller still. Only {crash['invested']:.0%} of the "
        "money was in stocks.",
        "",
        "**The new limits of version 3 did not make a better system.** The same five factors with "
        f"the rules of version 2 made more profit ({old['yearly']:.1%} per year) and had a better "
        f"Sharpe ({old['sharpe']:.2f} against {ours['sharpe']:.2f}) in all three groups. The new "
        "limits made the worst drop smaller. Without them, it was above 20% in group 2.",
        "",
        "**Read this test with care.**",
        "",
        "- **Only companies that still exist are in the test.** Banks such as Lehman Brothers and "
        "Washington Mutual are missing. So 2008 looks better than it was, for all rows.",
        f"- All {buys_at_the_next_open()} buys happened at the open of the trading day after the "
        "decision. The report stops if one did not.",
        "- We and the AI know that 2008 was a crash. A trend factor and loss limits usually look "
        "good in a crash.",
        "- The three groups have the same years, so they are not three separate proofs. The "
        "industry codes are from today. The Sharpe uses a risk-free rate of 0, and cash earns "
        "nothing.",
        "- The rules of version 2 look better here. We do not go back to them, because we would "
        "choose with knowledge of the answer.",
    ]


def predictions() -> list[tuple[str, str, bool]]:
    """Prediction, result, correct?"""
    result = saved()
    groups = result["test"]
    v3_drop = [-g["v3"]["drawdown"] for g in groups]
    hold_drop = [-g["hold"]["drawdown"] for g in groups]
    gaps = [abs(g["v3"]["sharpe"] - g["v2_rules"]["sharpe"]) for g in groups]
    less = sum(g["v3"]["yearly"] < g["hold"]["yearly"] for g in groups)
    half = sum(a < b / 2 for a, b in zip(v3_drop, hold_drop, strict=True))
    close = sum(gap < 0.15 for gap in gaps)
    beaten = result["random"]["together"]["sharpe"]
    return [
        ("Less profit per year than buy and hold in at least 2 groups", f"{less} of 3", less >= 2),
        (
            "Risk passes: worst drop below 20% in all groups",
            ", ".join(f"{d:.1%}" for d in v3_drop),
            max(v3_drop) < 0.2,
        ),
        (
            "Worst drop less than half of that of buy and hold in all groups",
            f"{half} of 3",
            half == 3,
        ),
        ("Edge does not pass: below 95%", f"{beaten:.0%}", beaten < 0.95),
        (
            "Sharpe less than 0.15 away from the same factors with the rules of version 2, in all "
            "groups",
            ", ".join(f"{gap:.2f}" for gap in gaps),
            close == 3,
        ),
    ]


def plan_text() -> list[str]:
    result = saved()
    rows = [[text, found, "correct" if yes else "**wrong**"] for text, found, yes in predictions()]
    seal = json.loads(v3_open.SEAL.read_text())
    return [
        "",
        "## Version 3: what we predicted, and what happened",
        "",
        "We wrote the predictions and the pass lines in [V3_PLAN.md](V3_PLAN.md) before the "
        f"download. The rules were frozen at {seal['frozen_at'][11:19]} UTC on 28 December 2026, "
        f"GitHub received the seal at 04:58:54 UTC, and the test started at "
        f"{result['opened_at'][11:19]} UTC, after the download. Anyone can check "
        "the time of the push in the "
        "[public activity of the repository](https://github.com/rajyyug1132/conclave/activity).",
        "",
        *_table(["Prediction", "Result", ""], rows),
    ]


def limits() -> list[dict]:
    """Each target or limit: what we found in each group. A text with "missed" was not met.

    used: the worst value (or the average profit) as a share of the limit, for the page's rulers.
    """
    groups = [group["v3"] for group in saved()["test"]]
    events = [group["events"] for group in saved()["test"]]

    def acted(word: str) -> list[int]:
        return [sum(word in text for _, text in days) for days in events]

    def met(name: str, limit: float, digits: int = 1) -> list[str]:
        worst = [-group[name] for group in groups]
        return [f"{w:.{digits}%}, {'met' if w <= limit + 1e-9 else 'missed'}" for w in worst]

    average = [(1 + group["yearly"]) ** (1 / 12) - 1 for group in groups]
    profit = [
        f"average {a:.2%}, {'met' if a >= 0.01 else 'missed'}; "
        f"reached in {group['month_hits']:.0%} of months"
        for a, group in zip(average, groups, strict=True)
    ]
    months = [
        f"worst {-group['worst_month']:.1%}; acted {n} times"
        for group, n in zip(groups, acted("month loss"), strict=True)
    ]
    shares = [held_values(lab, lab.test()).div(lab.test().equity, axis=0) for lab in labs()]
    stocks = [float(share.max().max()) for share in shares]
    sectors = [
        float(sector_shares(lab, share).max().max())
        for lab, share in zip(labs(), shares, strict=True)
    ]
    halves = [f"started {n} times" for n in acted("half size starts")]
    losses = [
        f"{text}; the stop acted {group['sold_by']['stop']} times"
        for text, group in zip(met("worst_trade", 0.01, 2), saved()["test"], strict=True)
    ]
    losses_used = [-group["worst_trade"] / 0.01 for group in groups]
    months_used = [-group["worst_month"] / RULES.month_loss for group in groups]
    drops_used = [-group["drawdown"] / RULES.total_loss for group in groups]
    rows = [
        ("Profit in one month: 1%", profit, [a / 0.01 for a in average]),
        ("Loss on one trade: 1% of the account, with costs", losses, losses_used),
        (
            "One stock: 10% at a buy, back to 10% above 12%",
            [f"largest {x:.1%}" for x in stocks],
            [x / RULES.stock_high for x in stocks],
        ),
        (
            "One sector: 25% at a buy, back to 25% above 30%",
            [f"largest {x:.1%}" for x in sectors],
            [x / RULES.sector_high for x in sectors],
        ),
        ("Loss in one month: no new buys after 5%", months, months_used),
        ("Half size: from 10% below the highest value", halves, None),
        (
            "Total drop: sell all at 20% and stay out",
            met("drawdown", RULES.total_loss),
            drops_used,
        ),
    ]
    return [{"rule": rule, "groups": texts, "used": used} for rule, texts, used in rows]


def targets_text() -> list[str]:
    rows = [
        [row["rule"], *(text.replace("missed", "**missed**") for text in row["groups"])]
        for row in limits()
    ]
    return [
        "",
        "## Version 3: results against our targets and limits",
        "",
        *_table(["Target or limit", "Group 1", "Group 2", "Group 3"], rows),
        "",
        "The loss at a stop includes both costs, so a normal stop loses exactly 1.00%. A trade can "
        "lose a little more if the price jumps past the stop.",
    ]


def limits_off() -> list[dict]:
    """Version 3 with all limits, and then with one limit off."""
    runs = {"All limits on": {}} | LIMITS_OFF
    return [
        {
            "name": name,
            "groups": [
                {key: n[key] for key in ("yearly", "drawdown", "sharpe")}
                for n in without_a_limit(change)
            ],
        }
        for name, change in runs.items()
    ]


def limits_text() -> list[str]:
    rows = [
        [
            f"Off: {row['name']}" if i else "**Version 3, all limits on**",
            *(
                f"{n['yearly']:.1%}, {-n['drawdown']:.1%} ({n['sharpe']:.2f})"
                for n in row["groups"]
            ),
        ]
        for i, row in enumerate(limits_off())
    ]
    return [
        "",
        "## Version 3: did each limit help?",
        "",
        "We switch off one limit and keep the others. Each cell shows the profit per year, the "
        "worst drop and the Sharpe. We calculated this after the test, and we change no rule.",
        "",
        *_table(["", "Group 1", "Group 2", "Group 3"], rows),
        "",
        "- **Half size mattered most, in both directions.** In groups 1 and 3 it cost 2% to 3% of "
        "profit per year, mainly in 2009, 2010 and 2012 (see the table for each year). In group 2 "
        "it saved the system: without it, the account fell 20% in 2009, sold all and stayed out.",
        "- **Two limits never acted.** No stock grew above 12% and no account fell 20%. So this "
        "test says nothing about these two rules.",
        "- **The sector limit** acted only at buys, and changed little.",
    ]


def factors_text() -> list[str]:
    rows, always = [], []
    for k, name in enumerate(NAMES):
        why, finding, authors, link = SOURCES[name]
        changes = helped(k)
        if min(changes) > 0.005:
            always.append(name)
        rows.append(
            [
                f"**{name.capitalize()}**",
                f"{why}.",
                f"{finding} ([{authors}]({link})).",
                ", ".join(f"{score:+.1f}" for score in alone(k)),
                ", ".join(f"{change:+.2f}" for change in changes),
            ]
        )
    summary = ", ".join(always) if always else "none"
    bad = bad_years_of_strength()
    return [
        "",
        "## Version 3: why each factor, and did it help?",
        "",
        "**Alone:** did stocks with a higher vote have a better next month? The number is a "
        "t-value, and about 2 is normal proof. **Helped:** the Sharpe of version 3, minus its "
        "Sharpe if this factor always votes 0. Groups 1, 2 and 3.",
        "",
        *_table(["Factor", "Why we chose it", "What one source found", "Alone", "Helped"], rows),
        "",
        f"**Helped in all three groups: {summary}. No factor has proof here.** Strength made the "
        "result worse in all three groups. Stocks with a high strength vote had a worse next month "
        f"than the others in each year from {bad[0]} to {bad[-1]}, in all three groups. So the "
        "factor with the most famous source was our worst one in this test.",
        "",
        "**Later studies are less positive for three of these factors.**",
        "",
        "- *Trend:* the best simple rule on the Dow Jones index did not repeat its result in the "
        "next ten years ([Sullivan, Timmermann and White, 1998]("
        "https://www.fmg.ac.uk/sites/default/files/2020-11/dp303.pdf)).",
        "- *Strength:* it can lose a lot after a market fall, when prices move a lot and the "
        "market recovers ([Daniel and Moskowitz, 2016](https://www.nber.org/papers/w20439)). Our "
        f"test years look the same: the score was negative from {bad[0]} to {bad[-1]}.",
        "- *Calm:* less risk when prices move a lot did not give a better result in general "
        "([Cederburg, O'Doherty, Wang and Yan, 2020]("
        "https://www.lehigh.edu/~xuy219/research/COWY.pdf)).",
        "",
        "**About the sources.** We looked for them on 28 December, after we chose the factors. So "
        "they explain the ideas, but they were not the reason for our choice. We read the "
        "summary of each paper, and not the full paper. Their rules are not the same as "
        "ours.",
        "",
        "**Where our own factor came from.** The AI assistant proposed the filing heartbeat in its "
        "first plan on 27 December 2026, and named no source. On the same evening, it had read "
        "notes about StockRAG, an earlier project of Yyug that works with SEC reports. That is "
        "probably the origin, but we cannot prove it. **The idea is not new:** one day later, we "
        "found that Zhao had published a close idea in 2017. That paper compares companies by how "
        "often they file. Our factor compares a company with its own normal rate, and it leaves "
        "out planned reports.",
    ]


def luck_text() -> list[str]:
    random = saved()["random"]
    columns = [*random["groups"], random["together"]]
    names = {"sharpe": "Better Sharpe", "drawdown": "Smaller worst drop", "yearly": "More profit"}
    rows = [[text, *(f"{found[key]:.0%}" for found in columns)] for key, text in names.items()]
    return [
        "",
        "## Version 3: is it luck?",
        "",
        f"We moved all five votes of all stocks together, to all {random['runs']} possible dates. "
        "The table shows the share of these runs that version 3 beats. The main number is the "
        "Sharpe of all groups together. Proof needs 95%.",
        "",
        *_table(["Version 3 has", "Group 1", "Group 2", "Group 3", "**All together**"], rows),
        "",
        "**Answer: we have no proof of an edge.** The number is below the line that we set "
        "before the test.",
    ]


def year_changes(equity: pd.Series) -> dict[str, float]:
    ends = equity.resample("YE").last()
    changes = ends / ends.shift(1).fillna(1) - 1
    return {str(day.year): float(change) for day, change in changes.items()}


def years_text() -> list[str]:
    lines = ["", "## Version 3: each year", ""]
    years = list(saved()["test"][0]["years"])
    rows = []
    for g, lab in enumerate(labs()):
        shown = {
            LABELS["v3"]: curves(g)["v3"],
            "Version 3 without half size": lab.test(half_size_loss=9).equity,
            LABELS["hold"]: curves(g)["hold"],
        }
        for name, equity in shown.items():
            changes = year_changes(equity).values()
            rows.append([str(g + 1), name, *(f"{change:.1%}" for change in changes)])
    trades = [group["v3"] for group in saved()["test"]]
    counts = "; ".join(
        f"group {g}: {n['trades']} trades, {n['win_rate']:.0%} with a profit, {n['days_held']:.0f} "
        "days on average"
        for g, n in enumerate(trades, 1)
    )
    held = holdings()
    average = [
        ["Stocks held at a close", *(f"{held[year]['stocks']:.1f}" for year in years)],
        ["Size of a new position", *(f"{held[year]['size']:.1%}" for year in years)],
        ["Money in stocks", *(f"{held[year]['invested']:.0%}" for year in years)],
    ]
    return [
        *lines,
        *_table(["Group", "", *years], rows),
        "",
        "**What version 3 held,** as an average of the three groups:",
        "",
        *_table(["", *years], average),
        "",
        counts[0].upper() + counts[1:] + ".",
    ]


def no_buys_text() -> list[str]:
    """How often a stock with a buy vote was not bought, and why."""
    counts = [Counter(x for days in no_buys(lab).values() for x in days.values()) for lab in labs()]
    rows = [[text, *(str(count[x]) for count in counts)] for x, text in NO_BUY.items()]
    return [
        "",
        "## Version 3: buy votes that did not buy",
        "",
        "One stock on one day is one case. The system does not save the reason, so the report "
        "finds it again from the trades and the limits, and it stops if one case has no reason.",
        "",
        *_table(["Reason", "Group 1", "Group 2", "Group 3"], rows),
    ]


def events_text() -> list[str]:
    """Each day when a limit of the account acted."""
    lines = ["", "## Version 3: when the limits acted", ""]
    for g, group in enumerate(saved()["test"], 1):
        months = [day for day, text in group["events"] if "month loss" in text]
        half, start = [], None
        for day, text in group["events"]:
            if "half size starts" in text:
                start = day
            elif "half size ends" in text:
                half.append(f"{start} to {day}")
                start = None
        half += [f"{start} until the end"] if start else []
        stops = [trade for trade in labs()[g - 1].test().trades if trade["why"] == "stop"]
        shown = ", ".join(f"{t['stock']} {t['sold']:%Y-%m-%d} ({t['account']:.2%})" for t in stops)
        lines += [
            f"**Group {g}**",
            "",
            f"- No new buys until the end of the month, from: {', '.join(months)}",
            f"- Half size: {', '.join(half)}",
            f"- Stops, with the loss of the account: {shown}",
            "- Sell all: never. Sell a part of a stock or a sector: never.",
            "",
        ]
        if group["v3"]["drawdown"] <= -RULES.total_loss or any(
            trade["parts"] for trade in labs()[g - 1].test().trades
        ):
            raise RuntimeError("A limit acted that this text calls never.")
    return lines[:-1]


def costs_text() -> list[str]:
    rows = []
    for cost in (0.0005, 0.001, 0.002, 0.005):
        results = [numbers(lab.test(cost=cost)) for lab in labs()]
        name = f"{cost:.2%}{' (our rule)' if cost == RULES.cost else ''}"
        rows.append([name, *(f"{n['yearly']:.1%} ({n['sharpe']:.2f})" for n in results)])
    return [
        "",
        "## Version 3: other costs",
        "",
        "Cost and slippage for each buy and each sell. In a crash, the real cost can be higher "
        "than 0.1%. Profit per year, and the Sharpe.",
        "",
        *_table(["Cost on each side", "Group 1", "Group 2", "Group 3"], rows),
    ]


def stocks_text() -> list[str]:
    result, universe = saved(), json.loads(v3_open.UNIVERSE.read_text())
    reasons = [[name, why] for name, why in result["skipped"].items()]
    groups = [f"- **Group {g}:** {', '.join(names)}" for g, names in enumerate(result["groups"], 1)]
    return [
        "",
        "## Version 3: which stocks are in the test, and which are missing",
        "",
        f"The S&P 500 had {universe['members']} members on {universe['day']}. We could not find an "
        f"SEC id of today for {len(universe['no_sec_id'])} of them: most of these companies were "
        f"bought, failed or changed their ticker. {len(universe['used_before'])} were in our older "
        f"groups. From the other {len(universe['companies'])} names, we drew "
        f"{len(reasons) + 87} until 87 passed.",
        "",
        *groups,
        "",
        f"These {len(reasons)} drawn names did not pass:",
        "",
        *_table(["Name", "Reason"], reasons),
    ]


def known_text(known: list[tuple[str, int, dict]]) -> list[str]:
    rows = [
        [years, str(group), f"{n['yearly']:.1%}", f"{-n['drawdown']:.1%}", f"{n['sharpe']:.2f}"]
        for years, group, n in known
    ]
    return [
        "",
        "## Version 3 on the years that we already knew",
        "",
        "This is not a test. We made version 3 with knowledge of these years.",
        "",
        *_table(["Years", "Group", "Profit per year", "Worst drop", "Sharpe"], rows),
    ]


def text(known: list[tuple[str, int, dict]]) -> list[str]:
    parts = (main_text, plan_text, targets_text, limits_text, factors_text, luck_text, years_text)
    details = (costs_text, no_buys_text, events_text, stocks_text)
    lines = [line for part in parts for line in part()] + known_text(known)
    return lines + [line for part in details for line in part()]


def panels() -> dict[str, dict[str, pd.Series]]:
    names = {"Rules of version 2": "v2_rules", "Buy and hold": "hold", "Version 3": "v3"}
    return {
        f"Group {g + 1}: value of $1.00": {name: curves(g)[key] for name, key in names.items()}
        for g in range(3)
    }
