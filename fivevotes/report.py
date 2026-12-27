"""Collect all numbers for the report and the demo page."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import json

import numpy as np
import pandas as pd

from . import data
from .experiments import Lab, curve_numbers, numbers, sharpe
from .factors import NAMES
from .settings import DESIGNS, MAIN, OPEN_PERIOD, VERSIONS

WEB = Path(__file__).resolve().parent.parent / "web"
REASONS = {
    "trend": {1: "price is above its 200-day average", 0: "price is near its 200-day average", -1: "price is below its 200-day average"},
    "strength": {1: "6-month return is in the top third", 0: "6-month return is in the middle", -1: "6-month return is in the bottom third"},
    "dip": {1: "price fell more than normal this week", 0: "this week's move is normal", -1: "price rose more than normal this week"},
    "calm": {1: "price moves are smaller than normal", 0: "price moves are normal", -1: "price moves are larger than normal"},
    "heartbeat": {1: "no unplanned SEC report for 30 days", 0: "a normal number of SEC reports", -1: "more unplanned SEC reports than normal"},
    "profit growth": {1: "profit grew more than 10% in one year", 0: "profit changed by less than 10%, or there is no report", -1: "profit fell more than 10% in one year"},
}


def reason(votes) -> str:
    """The votes in words, strongest side first, for example: +4: price is above ... Against: ..."""
    side = lambda v: ", ".join(REASONS[n][v] for n, x in zip(NAMES, votes) if x == v)
    return f"{sum(votes):+d} votes. For: {side(1) or 'none'}. Against: {side(-1) or 'none'}."


def decision(total: int) -> str:
    return "BUY" if total >= MAIN.buy_at else "SELL" if total <= MAIN.sell_at else "STAY OUT"


def _plain(x):
    if isinstance(x, dict):
        return {k: _plain(v) for k, v in x.items()}
    if isinstance(x, (np.floating, float)):
        return round(float(x), 5)
    return int(x) if isinstance(x, np.integer) else x


def year_returns(equity: pd.Series) -> dict:
    last = equity.resample("YE").last()
    return {str(d.year): float(v) for d, v in (last / last.shift(1).fillna(1) - 1).items()}


def study(period, note: str, shuffles: int = 500) -> dict:
    """All tests for one period: main run, comparisons, nine cut-offs, four designs, costs and shuffled votes."""
    market = data.load()
    lab = Lab(market, period)
    main = lab.test(note=f"{note} main")
    invested = numbers(main)["invested"]
    months = main.equity.resample("ME").last()
    random = [lab.shuffled(NAMES, shuffles, seed=11, measure=m) for m in (sharpe, lambda e: curve_numbers(e)["drawdown"])]
    out = dict(
        period=list(period), main=numbers(main), hold=curve_numbers(lab.buy_and_hold()),
        hold_same_share=curve_numbers(lab.buy_and_hold(invested)),
        years=year_returns(main.equity), hold_years=year_returns(lab.buy_and_hold()),
        months={f"{d:%Y-%m}": v for d, v in (months / months.shift(1).fillna(1) - 1).items()},
        versions={f"{b:+d}/{s:+d}": numbers(lab.test(replace(MAIN, buy_at=b, sell_at=s), note=f"{note} cut-offs {b:+d}/{s:+d}")) for b, s in VERSIONS},
        designs={k: numbers(Lab(market, period, s).test(note=f"{note} design {k}")) for k, s in DESIGNS.items()},
        costs={f"{c:.2%}": numbers(lab.test(replace(MAIN, cost_per_side=c), note=f"{note} cost {c:.2%}")) for c in (0.0005, 0.001, 0.002)},
        shuffle={n: float((sharpe(main.equity) > lab.shuffled([n], shuffles)).mean()) for n in NAMES}
        | dict(all_five=float((sharpe(main.equity) > random[0]).mean()),
               all_five_drop=float((curve_numbers(main.equity)["drawdown"] > random[1]).mean())),
        sold_by=pd.DataFrame(main.trades).why.value_counts().to_dict(), limit_events=len(main.events))
    return _plain(out)


def pack(votes) -> str:
    """The five votes of each day as two characters, for a small file."""
    return "".join(chr(35 + int(sum((day[k] + 1) * 3 ** k for k in range(4)))) + "012"[int(day[4]) + 1] for day in votes.T)


def weekly(count: int) -> np.ndarray:
    """One point per week and the last day, to keep the file small."""
    return np.unique(np.append(np.arange(0, count, 5), count - 1))


def curve(equity: pd.Series) -> list[float]:
    return [round(float(v), 4) for v in equity.to_numpy()[weekly(len(equity))]]


def page_data(period) -> dict:
    """Curves, trades and votes of version 1 for the demo page."""
    lab = Lab(data.load(), period)
    index = lab.market.close.index[lab.window]
    main = lab.test()
    votes = lab.votes[:, lab.window]
    row = {d: i for i, d in enumerate(lab.market.close.index)}
    names = list(lab.market.close.columns)
    switches = {}
    for keep in product("01", repeat=5):
        muted = [n for n, k in zip(NAMES, keep) if k == "0"]
        if len(muted) < 5:
            r = lab.without(*muted)
            switches["".join(keep)] = dict(curve=curve(r.equity), **{k: _plain(v) for k, v in curve_numbers(r.equity).items() if k in ("yearly", "drawdown", "sharpe")})
    return dict(
        days=[f"{d:%Y-%m-%d}" for d in index[weekly(len(index))]], hold=curve(lab.buy_and_hold()), switches=switches,
        all_days=[f"{d:%Y-%m-%d}" for d in index],
        votes={n: pack(votes[:, :, i]) for i, n in enumerate(names)},
        trades=[dict(stock=t["stock"], bought=f"{t['bought']:%Y-%m-%d}", sold=f"{t['sold']:%Y-%m-%d}", buy=round(t["buy_price"], 2), sell=round(t["sell_price"], 2),
                     result=round(t["result"], 4), why=t["why"], votes=[int(lab.votes[k, row[t["signal"]], names.index(t["stock"])]) for k in range(5)]) for t in main.trades])


def text_report(periods: dict) -> str:
    """BACKTEST.md: profit by year and month, win rate, worst drop, and the results against the targets."""
    lines = ["# Backtest report, version 1", "", "Made by `python -m fivevotes report`. Costs are included. All numbers are also in `BACKTEST.json`."]
    for title, p in periods.items():
        m, months = p["main"], p["months"]
        met = lambda ok: "met" if ok else "**missed**"
        lines += ["", f"## {title}", "", "| Target or limit | Rule | Result | |", "|---|---|---|---|",
                  f"| Monthly profit | {MAIN.month_target:.0%} | reached in {m['month_hits']:.0%} of {m['months']} months; average month {np.mean(list(months.values())):.2%} | {met(np.mean(list(months.values())) >= MAIN.month_target)} |",
                  f"| Loss on one trade | {MAIN.risk_per_trade:.0%} of the account | worst {-m['worst_trade']:.2%} | {met(-m['worst_trade'] <= MAIN.risk_per_trade)} |",
                  f"| Loss in one month | no new buys after {MAIN.month_loss_limit:.0%} | worst month {-m['worst_month']:.1%}; the rule stopped new buys {p['limit_events']} times | |",
                  f"| Total loss | sell all at {MAIN.total_loss_limit:.0%} | worst drop {-m['drawdown']:.1%} | {met(-m['drawdown'] <= MAIN.total_loss_limit)} |",
                  "", f"{m['trades']} trades, {m['win_rate']:.0%} won. Average win {m['average_win']:.1%}, average loss {m['average_loss']:.1%}, average time {m['days_held']:.0f} days.",
                  "", "| Year | Five Votes | Buy and hold | " + " | ".join("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()) + " |", "|" + "---|" * 15]
        for y, v in p["years"].items():
            lines.append(f"| {y} | **{v:.1%}** | {p['hold_years'][y]:.1%} | " + " | ".join(f"{months[f'{y}-{k:02d}']:.1%}" for k in range(1, 13)) + " |")
    return "\n".join(lines) + "\n"


def v2_text(r: dict) -> str:
    """The part of BACKTEST.md for version 2."""
    row = lambda name, n: f"| {name} | {n['yearly']:.1%} | {-n['drawdown']:.1%} | {n['sharpe']:.2f} |"
    lines = ["", "# Version 2", "", "Three groups of 29 new stocks. The rules were frozen before the download."]
    for title, key in (("2023 to 2026, the main result", "new_2023_2026"), ("2014 to 2022", "new_2014_2022")):
        for g, x in enumerate(r[key], 1):
            m = x["v2"]
            lines += ["", f"## Group {g}, {title}", "", "| | Profit per year | Worst drop | Sharpe |", "|---|---|---|---|", row("**Version 2**", m), row("Version 1", x["v1"]),
                      row("Buy and hold", x["hold"]), row("Buy and hold, same money invested", x["hold_same_share"]), "",
                      f"{m['trades']} trades, {m['win_rate']:.0%} won. The 1% monthly target was reached in {m['month_hits']:.0%} of the months. Worst trade {-m['worst_trade']:.2%} of the account. "
                      f"Better Sharpe than {x['beats_random']:.0%} of 500 runs with random dates.", "", "| Year | " + " | ".join(x["years"]) + " |", "|---|" + "---|" * len(x["years"]),
                      "| Version 2 | " + " | ".join(f"{v:.1%}" for v in x["years"].values()) + " |"]
    return "\n".join(lines) + "\n"


def limits_reached(result) -> dict:
    """How often each limit stopped the system, and the most stocks that it held on one day."""
    held = [sum(t["bought"] <= day < t["sold"] for t in result.trades) for day in result.equity.index]
    return dict(month=sum("month" in text for _, text in result.events), total=sum("total" in text for _, text in result.events), stocks=max(held))


def v2_page() -> dict:
    """Curves, votes and trades of version 2 on the new stocks in 2023 to 2026. Also writes trades_v2.csv."""
    from . import v2
    from .settings import SEALED_PERIOD
    rows, page = [], dict(names=v2.CHOSEN, buy=v2.MAIN_V2.buy_at, sell=v2.MAIN_V2.sell_at, limits={k: getattr(v2.MAIN_V2, k) for k in ("risk_per_trade", "month_loss_limit", "total_loss_limit", "max_positions", "max_position")}, groups=[], votes={}, trades=[])
    for g in range(1, v2.GROUPS + 1):
        market, facts = v2.load(data.DATA / f"new{g}")
        lab = v2.Lab2(market, facts, v2.CHOSEN, SEALED_PERIOD, v2.MAIN_V2)
        names, days = list(market.close.columns), market.close.index
        page["all_days"] = [f"{d:%Y-%m-%d}" for d in days[lab.window]]
        page["days"] = [page["all_days"][i] for i in weekly(len(page["all_days"]))]
        result = lab.test()
        runs = dict(v2=result.equity, v1=Lab(market, SEALED_PERIOD, MAIN).test().equity, hold=lab.buy_and_hold())
        page["groups"].append({k: curve(e) for k, e in runs.items()} | dict(stocks=names, reached=limits_reached(result), years={k: _plain(year_returns(e)) for k, e in runs.items()}))
        page["votes"] |= {n: pack(lab.votes[:, lab.window, i]) for i, n in enumerate(names)}
        for t in result.trades:
            votes = lab.votes[:, days.get_loc(t["signal"]), names.index(t["stock"])]
            side = lambda v: " + ".join(n for n, x in zip(v2.CHOSEN, votes) if x == v) or "none"
            rows.append(dict(group=g, stock=t["stock"], bought=t["bought"].date(), sold=t["sold"].date(), result=f"{t['result']:.2%}", votes=f"{votes.sum():+d}", votes_for=side(1), votes_against=side(-1), sold_because=t["why"]))
            page["trades"].append(dict(stock=t["stock"], bought=f"{t['bought']:%Y-%m-%d}", sold=f"{t['sold']:%Y-%m-%d}", result=round(t["result"], 4), why=t["why"], votes=[int(v) for v in votes]))
    pd.DataFrame(rows).to_csv(WEB.parent / "trades_v2.csv", index=False)
    return page


def build() -> None:
    from .seal import RESULT, SEAL
    from .v2 import RESULT as RESULT_V2
    WEB.mkdir(exist_ok=True)
    read = lambda f: json.loads(f.read_text()) if f.exists() else None
    out = dict(names=NAMES, reasons=REASONS, buy=MAIN.buy_at, sell=MAIN.sell_at, open=study(OPEN_PERIOD, note="report"), open_page=page_data(OPEN_PERIOD), seal=read(SEAL), sealed=read(RESULT), v2=read(RESULT_V2))
    if out["sealed"]:
        out["sealed_page"] = page_data(out["sealed"]["period"])
    if out["v2"]:
        out["v2_page"] = v2_page()
    (WEB / "data.json").write_text(json.dumps(out, separators=(",", ":")))
    (WEB.parent / "BACKTEST.json").write_text(json.dumps(dict(open=out["open"], sealed=out["sealed"]), indent=1) + "\n")
    periods = {"Built on: 2014 to 2022": out["open"]} | ({"Sealed test: 2023 to 2026": out["sealed"]} if out["sealed"] else {})
    (WEB.parent / "BACKTEST.md").write_text(text_report(periods) + (v2_text(out["v2"]) if out["v2"] else ""))
