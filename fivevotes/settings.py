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
    # 5 Filing heartbeat: surprise 8-K reports against the normal rate of that company.
    filing_days: int = 30
    filing_normal_days: int = 730
    filing_size: float = 1.5
    # Position size and stop.
    risk_per_trade: float = 0.01
    stop_in_atr: float = 3.0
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


MAIN = Settings()
# Fixed before the first run. The main version stays the main version, whatever the results are.
VERSIONS = [Settings(buy_at=b, sell_at=s) for b in (2, 3, 4) for s in (0, -1, -2)]
