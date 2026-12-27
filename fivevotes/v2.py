"""Version 2. The plan is in V2_PLAN.md. Version 1 stays unchanged in the other files."""
from dataclasses import replace
from pathlib import Path
import hashlib
import json
import random
import time

import numpy as np
import pandas as pd

from . import data, factors
from .backtest import average_true_range
from .data import DATA, Market
from .experiments import Lab, curve_numbers, numbers, sharpe
from .factors import _votes
from .seal import RULE_FILES, now
from .settings import MAIN, OPEN_PERIOD, SEALED_PERIOD, STOCKS, Settings

BASE = Settings(stop_moves_up=False, stop_in_atr=8, max_position=0.10, max_positions=12, month_loss_limit=0.05, total_loss_limit=0.20)
CUT_OFFS = [(2, 0), (2, -1), (3, 0), (3, -1)]
TAGS = {"profit": ["NetIncomeLoss", "ProfitLoss"], "shares": ["WeightedAverageNumberOfDilutedSharesOutstanding"]}


def fetch_facts(ticker: str, companies: list[int], last_day: str) -> list[dict]:
    """Change against one year before, for profit and share count. Both numbers come from the same report."""
    rows = []
    for company in companies:
        facts = data._get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{company:010d}.json")["facts"].get("us-gaap", {})
        for name, tags in TAGS.items():
            entries = pd.DataFrame([e for tag in tags for unit in facts.get(tag, {}).get("units", {}).values() for e in unit if "start" in e][:200000])
            if entries.empty:
                continue
            entries = entries[entries.form.isin(["10-Q", "10-K"]) & (entries.filed <= last_day)]
            days = (pd.to_datetime(entries.end) - pd.to_datetime(entries.start)).dt.days
            entries = entries[np.where(entries.form == "10-K", days.between(350, 380), days.between(80, 100))]
            for (_, filed), report in entries.groupby(["accn", "filed"]):
                now = report.loc[pd.to_datetime(report.end).idxmax()]
                gap = (pd.Timestamp(now.end) - pd.to_datetime(report.end)).dt.days
                before = report[gap.between(350, 380)]
                if len(before) and before.val.iloc[0] != 0:
                    rows.append(dict(ticker=ticker, date=filed, name=name, change=(now.val - before.val.iloc[0]) / abs(before.val.iloc[0])))
    return rows


def _latest(m: Market, facts: pd.DataFrame, name: str) -> pd.DataFrame:
    """The newest reported change, from the day after the filing date, for at most 200 days."""
    table = facts[facts.name == name].groupby(["date", "ticker"]).change.last().unstack()
    days = pd.date_range(facts.date.min(), m.close.index[-1])
    return table.reindex(index=days, columns=m.close.columns).ffill(limit=200).shift(1).reindex(m.close.index)


def candidates(m: Market, facts: pd.DataFrame, s: Settings = BASE) -> dict[str, pd.DataFrame]:
    high = m.close / m.close.rolling(252).max() - 1
    steady = m.close.pct_change().rolling(252).std().rank(axis=1, pct=True)
    profit, shares = _latest(m, facts, "profit"), _latest(m, facts, "shares")
    return factors.all_votes(m, s) | {
        "year high": _votes(high, high > -0.05, high < -0.20),
        "steady": _votes(steady, steady <= 1 / 3, steady > 2 / 3),
        "profit growth": _votes(profit, profit > 0.10, profit < -0.10),
        "share shrink": _votes(shares, shares < -0.01, shares > 0.01),
        "serious filings": factors.heartbeat(m, replace(s, filing_serious_only=True)),
    }


def alone(m: Market, votes: pd.DataFrame, period) -> pd.Series:
    """Monthly correlation between the votes and the return of the next 21 trading days, open to open."""
    ahead = (m.open.shift(-22) / m.open.shift(-1) - 1).loc[period[0]:period[1]].iloc[::21]
    ahead = ahead[ahead.notna().all(axis=1)]
    return votes.loc[ahead.index].corrwith(ahead, axis=1).fillna(0)


def t_value(x: pd.Series) -> float:
    return float(x.mean() / x.std() * np.sqrt(len(x))) if x.std() > 0 else 0.0


def choose(votes: dict, scores: dict, period, count: int = 5) -> list[str]:
    flat = pd.DataFrame({n: v.loc[period[0]:period[1]].to_numpy().ravel() for n, v in votes.items()}).corr()
    picked = []
    for name in sorted(scores, key=scores.get, reverse=True):
        if len(picked) < count and all(flat.loc[name, p] <= 0.6 for p in picked):
            picked.append(name)
    return picked


class Lab2(Lab):
    """The same tests as version 1, with the chosen five factors."""

    def __init__(self, market: Market, facts: pd.DataFrame, names: list[str], period, settings: Settings = BASE):
        self.market, self.period, self.settings, self.names = market, period, settings, names
        votes = candidates(market, facts, settings)
        self.votes = np.stack([votes[n].to_numpy() for n in names])
        self.rank = factors.strength_rank(market, settings).fillna(0).to_numpy()
        self.atr = average_true_range(market, settings.atr_days).to_numpy()
        days = market.close.index
        self.window = slice(days.searchsorted(period[0]), days.searchsorted(period[1], side="right"))

    def shuffled(self, chosen, runs: int, seed: int = 7, measure=sharpe) -> np.ndarray:
        """Move the votes of some factors, by their number, to other dates."""
        rng, found, length = np.random.default_rng(seed), [], self.window.stop - self.window.start
        for _ in range(runs):
            votes = self.votes.copy()
            for k in chosen:
                votes[k, self.window] = np.roll(votes[k, self.window], rng.integers(60, length - 60), axis=0)
            found.append(measure(self.test(votes=votes).equity))
        return np.array(found)


def load(folder: Path) -> tuple[Market, pd.DataFrame]:
    return data.load(folder), pd.read_csv(folder / "facts.csv", parse_dates=["date"])


def fetch_old_facts() -> None:
    rows = []
    for ticker, companies in STOCKS.items():
        rows += fetch_facts(ticker, companies, SEALED_PERIOD[1])
        time.sleep(0.2)
    pd.DataFrame(rows).to_csv(DATA / "facts.csv", index=False)


# ---- Frozen on 27 Dec 2026, chosen by the rules in V2_PLAN.md with the old stocks in 2014 to 2022 ----
CHOSEN = ["strength", "calm", "dip", "trend", "profit growth"]
MAIN_V2 = replace(BASE, buy_at=3, sell_at=0)
SEED, GROUP, GROUPS = 2027, 29, 3
ROOT = DATA.parent
SEAL, RESULT, UNIVERSE = ROOT / "SEAL_V2.json", ROOT / "RESULT_V2.json", ROOT / "universe_v2.json"
PREDICTION = [
    "In 2023 to 2026, version 2 makes less profit per year than buy and hold in at least 2 of the 3 groups.",
    "In 2023 to 2026, the worst drop of version 2 is smaller than the worst drop of buy and hold in at least 2 of the 3 groups.",
    "In 2023 to 2026, version 2 has a better Sharpe than version 1 in at least 2 of the 3 groups.",
]


def draw() -> list[str]:
    """All possible new stocks in a fixed random order."""
    names = sorted(json.loads(UNIVERSE.read_text())["companies"])
    random.Random(SEED).shuffle(names)
    return names


def rules_hash() -> str:
    files = [ROOT / "fivevotes" / f for f in (*RULE_FILES, "v2.py")] + [UNIVERSE]
    return hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()[:16]


def freeze() -> None:
    if RESULT.exists():
        raise SystemExit("Version 2 is already tested.")
    SEAL.write_text(json.dumps(dict(frozen_at=now(), rules=rules_hash(), factors=CHOSEN, buy_at=3, sell_at=0, first_drawn=draw()[:10], prediction=PREDICTION), indent=2) + "\n")


def fetch_new(last_day: str) -> dict:
    """Take the drawn names one by one. A name needs prices for all days and profit reports since 2013."""
    companies, taken, skipped = json.loads(UNIVERSE.read_text())["companies"], [], {}
    days = data.load().close.index
    prices, filings, facts = {}, [], []
    for name in draw():
        if len(taken) == GROUP * GROUPS:
            break
        try:
            table = data.fetch_prices(name.replace(".", "-"), last_day).reindex(days)
            if table.isna().any().any():
                raise ValueError("no prices for all days")
            rows = fetch_facts(name, [companies[name]], last_day)
            if not any(r["name"] == "profit" and r["date"] < "2013-06-01" for r in rows):
                raise ValueError("no profit reports since 2013")
            reports = data.fetch_filings(name, last_day, [companies[name]])
        except (ValueError, KeyError, TypeError, OSError) as error:
            skipped[name] = f"{type(error).__name__}: {error}"[:80]
            continue
        taken.append(name)
        prices[name], facts, filings = table, facts + rows, filings + reports
        time.sleep(0.2)
    for g in range(GROUPS):
        names, folder = taken[g * GROUP:(g + 1) * GROUP], DATA / f"new{g + 1}"
        folder.mkdir(parents=True, exist_ok=True)
        pd.concat({n: prices[n] for n in names}, axis=1).to_csv(folder / "prices.csv")
        pd.DataFrame([r for r in filings if r["ticker"] in names]).drop_duplicates().to_csv(folder / "filings.csv", index=False)
        pd.DataFrame([r for r in facts if r["ticker"] in names]).to_csv(folder / "facts.csv", index=False)
    return dict(groups=[taken[g * GROUP:(g + 1) * GROUP] for g in range(GROUPS)], skipped=skipped)


def study(folder: Path, period, note: str, shuffles: int = 500) -> dict:
    market, facts = load(folder)
    lab = Lab2(market, facts, CHOSEN, period, MAIN_V2)
    main = lab.test(note=f"{note} v2")
    drop = lambda e: curve_numbers(e)["drawdown"]
    random_votes = lambda measure: lab.shuffled(range(5), shuffles, seed=11, measure=measure)
    return dict(v2=numbers(main), v1=numbers(Lab(market, period, MAIN).test(note=f"{note} v1")), hold=curve_numbers(lab.buy_and_hold()),
                hold_same_share=curve_numbers(lab.buy_and_hold(numbers(main)["invested"])),
                cut_offs={f"{b:+d}/{s:+d}": numbers(lab.test(replace(MAIN_V2, buy_at=b, sell_at=s), note=f"{note} v2 {b:+d}/{s:+d}")) for b, s in CUT_OFFS},
                beats_random=float((sharpe(main.equity) > random_votes(sharpe)).mean()), beats_random_drop=float((drop(main.equity) > random_votes(drop)).mean()),
                sold_by=pd.DataFrame(main.trades).why.value_counts().to_dict(), years={str(d.year): float(v) for d, v in (main.equity.resample("YE").last() / main.equity.resample("YE").last().shift(1).fillna(1) - 1).items()})


def open_new() -> dict:
    if json.loads(SEAL.read_text())["rules"] != rules_hash():
        raise SystemExit("The rules changed after the freeze. Refused.")
    if RESULT.exists():
        return json.loads(RESULT.read_text())
    result = dict(opened_at=now(), **fetch_new(SEALED_PERIOD[1]))
    for name, period in (("new_2023_2026", SEALED_PERIOD), ("new_2014_2022", OPEN_PERIOD)):
        result[name] = [study(DATA / f"new{g}", period, f"NEW STOCKS group {g}") for g in range(1, GROUPS + 1)]
    result["old_2014_2022"], result["old_2023_2026"] = (study(DATA, p, "v2 old stocks") for p in (OPEN_PERIOD, SEALED_PERIOD))
    RESULT.write_text(json.dumps(result, indent=1, default=float) + "\n")
    return result
