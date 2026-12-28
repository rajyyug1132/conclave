"""The one test of version 3: 2007 to 2013, on stocks that we never used. The plan is in V3_PLAN.md.

First freeze and push. Only after that, open_test() downloads the stocks and tests one time.
"""

import hashlib
import json
import random
import re
import time
from concurrent.futures import ProcessPoolExecutor
from urllib.error import HTTPError

import numpy as np
import pandas as pd

from . import data, v2
from .backtest import run as run_v2
from .data import DATA, PRICES, Market
from .experiments import curve_numbers, numbers
from .seal import ROOT, RULE_FILES, now
from .v3 import RULES, Lab3

PERIOD = ("2007-01-03", "2013-12-31")
FIRST_PRICE, FIRST_FILING, LAST_DAY = "2005-01-03", "2004-08-23", "2013-12-31"
SEED, SIZE, GROUPS = 2007, 29, 3
UNIVERSE, SEAL, RESULT = (ROOT / f for f in ("universe_v3.json", "SEAL_V3.json", "RESULT_V3.json"))
FOLDER = DATA / "v3"
SEALED_CODE = (*RULE_FILES, "v2.py", "v3.py", "v3_open.py")


# ---- Seal ----


def rules_hash() -> str:
    files = [ROOT / "fivevotes" / name for name in SEALED_CODE] + [UNIVERSE, ROOT / "V3_PLAN.md"]
    return hashlib.sha256(b"".join(file.read_bytes() for file in files)).hexdigest()[:16]


def freeze() -> None:
    if RESULT.exists():
        raise SystemExit("Version 3 is already tested.")
    seal = {"frozen_at": now(), "rules": rules_hash(), "period": PERIOD, "seed": SEED}
    seal |= {"covers": [*SEALED_CODE, UNIVERSE.name, "V3_PLAN.md"], "first_drawn": draw()[:10]}
    SEAL.write_text(json.dumps(seal, indent=2) + "\n")
    print("Frozen. Commit and push SEAL_V3.json, and check the push, before you open the test.")


def check_seal() -> None:
    if not SEAL.exists() or json.loads(SEAL.read_text())["rules"] != rules_hash():
        raise SystemExit("Version 3 is not frozen, or its rules changed after the freeze. Refused.")


# ---- Download ----


def draw() -> list[str]:
    """All possible stocks in a fixed random order."""
    names = sorted(json.loads(UNIVERSE.read_text())["companies"])
    random.Random(SEED).shuffle(names)
    return names


def fetch_prices(ticker: str) -> pd.DataFrame:
    """Daily prices from 2005 to 2013. Dividends count as return, as in data.py."""
    start = int(pd.Timestamp(FIRST_PRICE).timestamp())
    end = int((pd.Timestamp(LAST_DAY) + pd.Timedelta(days=1)).timestamp())
    url = "https://query1.finance.yahoo.com/v8/finance/chart/"
    found = data._get(f"{url}{ticker}?period1={start}&period2={end}&interval=1d")
    found = found["chart"]["result"][0]
    times = pd.to_datetime(found["timestamp"], unit="s", utc=True)
    days = times.tz_convert("America/New_York").normalize().tz_localize(None)
    table = pd.DataFrame(found["indicators"]["quote"][0], index=days)[PRICES]
    adjusted = pd.Series(found["indicators"]["adjclose"][0]["adjclose"], index=days)
    return table.mul(adjusted / table.close, axis=0)


def fetch_company(ticker: str, company: int) -> tuple[dict, list[dict]]:
    """The SEC file of one company, and its 8-K reports from August 2004 to 2013."""
    main = data._get(f"https://data.sec.gov/submissions/CIK{company:010d}.json")
    pages = [main["filings"]["recent"]]
    for page in main["filings"]["files"]:
        if page["filingTo"] >= FIRST_FILING and page["filingFrom"] <= LAST_DAY:
            time.sleep(0.15)  # the SEC permits 10 requests each second
            pages.append(data._get(f"https://data.sec.gov/submissions/{page['name']}"))
    rows = []
    for page in pages:
        for form, day, items in zip(page["form"], page["filingDate"], page["items"], strict=True):
            if form == "8-K" and FIRST_FILING <= day <= LAST_DAY:
                rows.append({"ticker": ticker, "date": day, "items": items})
    return main, rows


def name_in_2006(main: dict) -> str:
    """The company name in the SEC file at the end of 2006."""
    for old in main.get("formerNames", []):
        if (old["from"] or "")[:10] <= "2006-12-31" <= (old["to"] or "9999")[:10]:
            return old["name"]
    return main["name"]


def same_company(one: str, other: str) -> bool:
    """The first four letters are equal, or two words are: "GRAINGER W W" is W. W. Grainger."""
    small = {"the", "inc", "corp", "corporation", "co", "company", "group", "of", "and"}
    words = [
        [w for w in re.findall(r"[a-z0-9]+", name.lower()) if w not in small]
        for name in (one, other)
    ]
    short = ["".join(w)[:4] for w in words]
    length = min(map(len, short))
    first_letters = length > 0 and short[0][:length] == short[1][:length]
    return first_letters or len(set(words[0]) & set(words[1])) >= 2


def problem(table: pd.DataFrame, main: dict, reports: list[dict], listed_name: str) -> str | None:
    """Why this stock cannot be in the test, by the rules of the plan."""
    if table.isna().any().any():
        return f"no prices on {int(table.isna().any(axis=1).sum())} of {len(table)} days"
    if (table <= 0).any().any():
        return "a price is not above zero"
    if not any(row["date"] < "2007-01-01" for row in reports):
        return "no 8-K report before 2007 under this SEC id"
    if not same_company(name_in_2006(main), listed_name):
        return f"another company: {name_in_2006(main)} and not {listed_name}"
    return None if main.get("sic") else "no industry code"


def fetch(names: list[str], companies: dict[str, list], folder=FOLDER) -> dict:
    """Take the names one by one until all groups are full. Write down each skipped name."""
    days = fetch_prices("SPY").index
    taken, skipped, sectors, prices, filings = [], {}, {}, {}, []
    for name in names:
        if len(taken) == SIZE * GROUPS:
            break
        company, listed_name = companies[name]
        try:
            table = fetch_prices(name.replace(".", "-")).reindex(days)
            main, reports = fetch_company(name, company)
            why = problem(table, main, reports, listed_name)
        except HTTPError as error:
            if error.code not in (400, 404):  # the site refused, so stop before any result
                raise
            why = f"no data for this ticker (HTTP {error.code})"
        except (ValueError, KeyError, TypeError) as error:
            why = f"no usable data: {type(error).__name__}"
        if why:
            skipped[name] = why
            continue
        taken.append(name)
        prices[name], sectors[name] = table, main["sic"]
        filings += reports
        time.sleep(0.2)
    size = min(SIZE, len(taken) // GROUPS)
    groups = [taken[g * size : (g + 1) * size] for g in range(GROUPS)]
    folder.mkdir(parents=True, exist_ok=True)
    pd.concat(prices, axis=1).to_csv(folder / "prices.csv")
    pd.DataFrame(filings).drop_duplicates().to_csv(folder / "filings.csv", index=False)
    return {"groups": groups, "skipped": skipped, "sic": sectors}


# ---- Test ----


def load(names: list[str], sic: dict[str, str], folder=FOLDER) -> Lab3:
    market = data.load(folder)
    filings = market.filings[market.filings.ticker.isin(names)]
    market = Market(*(getattr(market, price)[names] for price in PRICES), filings)
    return Lab3(market, {name: sic[name][:2] for name in names}, PERIOD, FIRST_FILING)


def buy_and_hold(lab: Lab3, share: float = 1.0) -> pd.Series:
    """Equal money in every stock on the first day. With share < 1, the rest is cash each day."""
    close = lab.market.close.iloc[lab.window]
    rise = (close / lab.market.open.iloc[lab.window.start]).mean(axis=1) * (1 - RULES.cost)
    if share == 1:
        return rise
    return (1 + share * rise.pct_change().fillna(rise.iloc[0] - 1)).cumprod()


def with_v2_rules(lab: Lab3):
    """The same five factors with the rules of version 2."""
    total = lab.votes.sum(axis=0)
    return run_v2(lab.market, total, lab.rank, lab.ranges, v2.MAIN_V2, lab.period)


def _moved_curves(job: tuple[Lab3, list[int]]) -> list[np.ndarray]:
    lab, moves = job
    return [lab.test(votes=lab.moved(days)).equity.to_numpy() for days in moves]


def moved_together(labs: list[Lab3]) -> dict:
    """Move all votes of all groups by the same number of days: all possible numbers.

    The share of these runs that version 3 beats, for each group and for all groups together.
    """
    length = labs[0].window.stop - labs[0].window.start
    moves = list(range(60, length - 60))
    with ProcessPoolExecutor() as pool:
        jobs = [(lab, moves[k::8]) for lab in labs for k in range(8)]
        parts = list(pool.map(_moved_curves, jobs))
    curves = [sum(parts[g * 8 : (g + 1) * 8], []) for g in range(len(labs))]
    own = [lab.test().equity for lab in labs]
    index = own[0].index
    curves.append([np.mean(runs, axis=0) for runs in zip(*curves, strict=True)])
    own.append(sum(own) / len(own))
    found = []
    for mine, runs in zip(own, curves, strict=True):
        n, others = curve_numbers(mine), [curve_numbers(pd.Series(run, index)) for run in runs]
        beats = {
            name: float(np.mean([n[name] > other[name] for other in others]))
            for name in ("sharpe", "drawdown", "yearly")
        }
        found.append(beats)
    return {"runs": len(moves), "groups": found[:-1], "together": found[-1]}


def study(labs: list[Lab3]) -> dict:
    groups, curves = [], []
    for lab in labs:
        result, old = lab.test(), with_v2_rules(lab)
        n = numbers(result)
        found = {"v3": result.equity, "v2_rules": old.equity, "hold": buy_and_hold(lab)}
        found["hold_same_share"] = buy_and_hold(lab, n["invested"])
        curves.append(found)
        ends = result.equity.resample("YE").last()
        groups.append(
            {
                "v3": n,
                "v2_rules": numbers(old),
                "hold": curve_numbers(found["hold"]),
                "hold_same_share": curve_numbers(found["hold_same_share"]),
                "years": {str(d.year): v for d, v in (ends / ends.shift(1).fillna(1) - 1).items()},
                "events": [[f"{day:%Y-%m-%d}", text] for day, text in result.events],
                "sold_by": pd.DataFrame(result.trades).why.value_counts().to_dict(),
                "parts": sum(trade["parts"] for trade in result.trades),
            }
        )
    together = {
        name: curve_numbers(sum(found[name] for found in curves) / len(curves))
        for name in curves[0]
    }
    return {"test": groups, "together": together, "random": moved_together(labs)}


def verdict(result: dict) -> dict:
    """The two pass lines of the plan."""
    drops = [-group["v3"]["drawdown"] for group in result["test"]]
    beaten = result["random"]["together"]["sharpe"]
    return {"risk": max(drops) < 0.20, "edge": beaten >= 0.95}


def open_test(again: bool = False) -> dict:
    """The first call downloads and tests. Later calls show the saved result, or repeat it."""
    check_seal()
    if RESULT.exists() and not again:
        return json.loads(RESULT.read_text())
    companies = json.loads(UNIVERSE.read_text())["companies"]
    stocks = fetch(draw(), companies)
    labs = [load(names, stocks["sic"]) for names in stocks["groups"]]
    result = {"opened_at": now(), **stocks, **study(labs)}
    result["passed"] = verdict(result)
    if not RESULT.exists():
        RESULT.write_text(json.dumps(result, indent=1, default=float) + "\n")
    return result
