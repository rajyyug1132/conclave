"""Download and load the data. Sealed prices are not on the disk until the seal is opened."""

import json
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .settings import STOCKS

DATA = Path(__file__).resolve().parent.parent / "data"
FIRST_PRICE_DAY = "2012-01-01"
PRICES = ["open", "high", "low", "close"]


@dataclass
class Market:
    open: pd.DataFrame
    high: pd.DataFrame
    low: pd.DataFrame
    close: pd.DataFrame
    filings: pd.DataFrame  # one row per 8-K report: ticker, date, items

    def cut(self, last_day) -> "Market":
        """The market as it was known at the end of last_day."""
        prices = [getattr(self, name).loc[:last_day] for name in PRICES]
        return Market(*prices, self.filings[self.filings.date <= pd.Timestamp(last_day)])


def _get(url: str) -> dict:  # v2.py is frozen and uses this name
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 five-votes-research/1.0"}
    )
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(request, timeout=30))
        except OSError as error:
            if attempt == 3 or getattr(error, "code", None) == 404:  # 404: it does not exist
                raise
            time.sleep(2**attempt)


def _quotes(ticker: str, last_day: str) -> tuple[pd.DataFrame, pd.Series]:
    """Open, high, low, close and volume of each day, and the close adjusted for dividends."""
    start = int(pd.Timestamp(FIRST_PRICE_DAY).timestamp())
    end = int((pd.Timestamp(last_day) + pd.Timedelta(days=1)).timestamp())
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        f"?period1={start}&period2={end}&interval=1d"
    )
    result = _get(url)["chart"]["result"][0]
    times = pd.to_datetime(result["timestamp"], unit="s", utc=True)
    days = times.tz_convert("America/New_York").normalize().tz_localize(None)
    adjusted = pd.Series(result["indicators"]["adjclose"][0]["adjclose"], index=days)
    return pd.DataFrame(result["indicators"]["quote"][0], index=days), adjusted


def fetch_prices(ticker: str, last_day: str) -> pd.DataFrame:
    quotes, adjusted = _quotes(ticker, last_day)
    # Scale all four prices so that dividends count as return.
    return quotes[PRICES].mul(adjusted / quotes.close, axis=0)


def fetch_volume(ticker: str, last_day: str) -> pd.Series:
    return _quotes(ticker, last_day)[0].volume


def fetch_filings(ticker: str, last_day: str, companies: list[int] | None = None) -> list[dict]:
    rows = []
    for company in companies or STOCKS[ticker]:
        main = _get(f"https://data.sec.gov/submissions/CIK{company:010d}.json")
        pages = [main["filings"]["recent"]]
        for page in main["filings"]["files"]:
            if page["filingTo"] >= "2011-06-01":
                pages.append(_get(f"https://data.sec.gov/submissions/{page['name']}"))
                time.sleep(0.15)  # the SEC permits 10 requests each second
        for page in pages:
            reports = zip(page["form"], page["filingDate"], page["items"], strict=True)
            for form, day, items in reports:
                if form == "8-K" and "2011-06-01" <= day <= last_day:
                    row = {"ticker": ticker, "date": day, "company": main["name"], "items": items}
                    rows.append(row)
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


def load(folder: Path | None = None) -> Market:
    folder = folder or DATA
    prices = pd.read_csv(folder / "prices.csv", header=[0, 1], index_col=0, parse_dates=True)
    filings = pd.read_csv(
        folder / "filings.csv", parse_dates=["date"], dtype={"items": str}, keep_default_na=False
    )
    return Market(*(prices.xs(name, axis=1, level=1) for name in PRICES), filings)
