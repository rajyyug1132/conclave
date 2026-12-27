"""Download and load the data. Sealed prices are not on the disk until the seal is opened."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import json
import time
import urllib.request

import pandas as pd

from .settings import STOCKS

DATA = Path(__file__).resolve().parent.parent / "data"
FIRST_PRICE_DAY = "2012-01-01"
SCHEDULED_ITEMS = {"2.02", "5.07"}  # earnings and annual votes: everybody expects these reports


@dataclass
class Market:
    open: pd.DataFrame
    high: pd.DataFrame
    low: pd.DataFrame
    close: pd.DataFrame
    filings: pd.DataFrame  # one row per surprise 8-K: ticker, date

    def cut(self, last_day) -> "Market":
        """The market as it was known at the end of last_day."""
        return Market(*(getattr(self, f).loc[:last_day] for f in ("open", "high", "low", "close")),
                      self.filings[self.filings.date <= pd.Timestamp(last_day)])


def _get(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 five-votes-research/1.0"})
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(request, timeout=30))
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def fetch_prices(ticker: str, last_day: str) -> pd.DataFrame:
    start, end = (int(pd.Timestamp(d).timestamp()) for d in (FIRST_PRICE_DAY, pd.Timestamp(last_day) + pd.Timedelta(days=1)))
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?period1={start}&period2={end}&interval=1d"
    result = _get(url)["chart"]["result"][0]
    days = pd.to_datetime(result["timestamp"], unit="s", utc=True).tz_convert("America/New_York").normalize().tz_localize(None)
    table = pd.DataFrame(result["indicators"]["quote"][0], index=days)[["open", "high", "low", "close"]]
    # Scale all four prices so that dividends count as return.
    ratio = pd.Series(result["indicators"]["adjclose"][0]["adjclose"], index=days) / table.close
    return table.mul(ratio, axis=0)


def fetch_filings(ticker: str, last_day: str) -> list[dict]:
    rows = []
    for company in STOCKS[ticker]:
        main = _get(f"https://data.sec.gov/submissions/CIK{company:010d}.json")
        pages = [main["filings"]["recent"]]
        for page in main["filings"]["files"]:
            if page["filingTo"] >= "2011-06-01":
                pages.append(_get(f"https://data.sec.gov/submissions/{page['name']}"))
                time.sleep(0.15)  # the SEC permits 10 requests each second
        for page in pages:
            for form, day, items in zip(page["form"], page["filingDate"], page["items"]):
                if form == "8-K" and "2011-06-01" <= day <= last_day and not SCHEDULED_ITEMS & set(items.split(",")):
                    rows.append({"ticker": ticker, "date": day, "company": main["name"], "items": items})
    return rows


def fetch(last_day: str) -> None:
    DATA.mkdir(exist_ok=True)
    prices, filings = {}, []
    for ticker in STOCKS:
        prices[ticker] = fetch_prices(ticker, last_day)
        filings += fetch_filings(ticker, last_day)
        time.sleep(0.3)
    pd.concat(prices, axis=1).to_csv(DATA / "prices.csv")
    pd.DataFrame(filings).drop_duplicates().to_csv(DATA / "filings.csv", index=False)


def load() -> Market:
    prices = pd.read_csv(DATA / "prices.csv", header=[0, 1], index_col=0, parse_dates=True)
    filings = pd.read_csv(DATA / "filings.csv", parse_dates=["date"])
    return Market(*(prices.xs(f, axis=1, level=1)[list(STOCKS)] for f in ("open", "high", "low", "close")), filings)
