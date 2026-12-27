"""Every rule of the system is in this file. Change a number here and run again."""
from dataclasses import asdict, dataclass
import hashlib
import json

OPEN_PERIOD = ("2014-01-02", "2022-12-30")    # used to build and test
SEALED_PERIOD = ("2023-01-03", "2026-12-24")  # opened one time, after the rules are frozen

# Dow 30 members in January 2014. DuPont is left out: after its 2017 merger the ticker is another company.
# The numbers are SEC company ids. Disney has two, because it got a new id in 2019.
STOCKS = {
    "AXP": [4962], "BA": [12927], "CAT": [18230], "CSCO": [858877], "CVX": [93410], "DIS": [1001039, 1744489],
    "GE": [40545], "GS": [886982], "HD": [354950], "IBM": [51143], "INTC": [50863], "JNJ": [200406],
    "JPM": [19617], "KO": [21344], "MCD": [63908], "MMM": [66740], "MRK": [310158], "MSFT": [789019],
    "NKE": [320187], "PFE": [78003], "PG": [80424], "RTX": [101829], "T": [732717], "TRV": [86312],
    "UNH": [731766], "V": [1403161], "VZ": [732712], "WMT": [104169], "XOM": [34088],
}


@dataclass(frozen=True)
class Settings:
    # Decision: each of the five factors votes -1, 0 or +1.
    buy_at: int = 3
    sell_at: int = -1
    # 1 Trend: price against its long average.
    trend_days: int = 200
    trend_band: float = 0.02
    # 2 Strength: six-month return, without the last month, ranked against the other stocks.
    strength_days: int = 126
    strength_skip: int = 21
    # 3 Dip: five-day move, measured in normal moves of that stock.
    dip_days: int = 5
    dip_size: float = 1.0
    dip_normal_days: int = 60
    # 4 Calm: recent volatility against the normal volatility of that stock.
    calm_days: int = 20
    calm_normal_days: int = 250
    calm_low: float = 0.9
    calm_high: float = 1.3
    # 5 Filing heartbeat: unplanned 8-K reports against the normal rate of that company.
    filing_serious_only: bool = False  # True: count only the serious types, and only warn (-1 or 0)
    filing_days: int = 30
    filing_normal_days: int = 730
    filing_size: float = 1.5
    # Position size and stop.
    risk_per_trade: float = 0.01
    stop_in_atr: float = 3.0
    stop_moves_up: bool = True  # False: the stop stays at the first level, so the votes decide most sales
    atr_days: int = 20
    max_position: float = 0.15
    max_positions: int = 8
    cost_per_side: float = 0.001
    # Target and limits.
    month_target: float = 0.01
    month_loss_limit: float = 0.03
    total_loss_limit: float = 0.15
    wait_days: int = 21

    def fingerprint(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()[:12]


# 8-K item codes. Planned: earnings and annual votes. Serious: a contract ends, bankruptcy, debt comes due early,
# restructuring, write-down, delisting notice, new auditor, old accounts not reliable, a leader leaves or arrives.
PLANNED_ITEMS = {"2.02", "5.07"}
SERIOUS_ITEMS = {"1.02", "1.03", "2.04", "2.05", "2.06", "3.01", "4.01", "4.02", "5.02"}

# Design 1 was tested first. Its results showed two weak spots: 65% of the filings it counts are routine, and
# 519 of 559 sales came from the stop and not from the votes. Designs 2 to 4 correct one or both.
# Choice rule, written before designs 2 to 4 were run: take the highest Sharpe on the open period.
# If two designs are less than 0.05 apart, take the one with more corrections. Report all four.
DESIGNS = {
    "1 first design": Settings(),
    "2 serious filings": Settings(filing_serious_only=True),
    "3 votes decide sales": Settings(stop_moves_up=False),
    "4 both": Settings(filing_serious_only=True, stop_moves_up=False),
}
MAIN = DESIGNS["1 first design"]
# Fixed before the first run. The cut-offs +3 and -1 stay the main ones, whatever the results are.
VERSIONS = [(b, s) for b in (2, 3, 4) for s in (0, -1, -2)]
