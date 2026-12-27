# Five Votes

A trading decision system for 29 large US stocks. Each day, five factors vote **+1, 0 or -1**. The total decides: **buy, sell or stay out**. Every decision shows its reasons.

Dumroo Hackathon 2026, Problem 1. Historical data only, no real money.

## Run it

```bash
pip install -r requirements.txt
python -m fivevotes fetch                    # about 1 minute; Yahoo Finance prices and SEC EDGAR filing dates
python -m fivevotes test                     # the backtest and the comparisons
python -m fivevotes explain BA 2020-02-28    # why did it decide this?
python -m pytest                             # needs no download
python -m fivevotes report && python -m http.server -d web    # the demo page, about 3 minutes
```

## The five factors

| Factor | +1 | -1 | Why we chose it |
|---|---|---|---|
| Trend | more than 2% above the 200-day average | more than 2% below | Long moves often continue, and it keeps us out of long falls |
| Strength | 6-month return in the top third | in the bottom third | Strong stocks often stay strong against the others; we skip the last month |
| Dip | fell more than one normal weekly move | rose more than one | It is better to buy after a small fall than after a jump |
| Calm | moves are smaller than its own normal | larger than its own normal | Big falls usually come when prices already move a lot |
| Filing heartbeat (our own) | no unplanned 8-K report for 30 days | many more than its own normal | Companies must report unplanned events to the SEC. A sudden burst can be a sign of trouble |

The filing heartbeat uses only the **date** of each report, and it counts from the next day. The idea came from earlier work with SEC filings.

## Trading rules (all in `fivevotes/settings.py`)

- **Entry:** +3 votes or more, at the next open. **Exit:** -1 vote or less, or a stop that starts 3 average daily ranges below the price and only moves up.
- **Size:** a planned loss of at most 1% of the account for each trade, at most 15% in one stock, at most 8 stocks, no borrowing.
- **Target:** 1% each month. We never add risk to reach it.
- **Limits:** after -3% in a month, no new buys until the next month. After -15% in total, sell all and wait 21 trading days.
- **Cost:** 0.1% for each buy and each sell.

## Results, 2014 to 2022

| | Five Votes | Buy and hold | Buy and hold, same money invested |
|---|---|---|---|
| Profit per year | 7.8% | 11.4% | 9.2% |
| Worst drop | -13.3% | -34.2% | -27.8% |
| Sharpe | 0.71 | 0.71 | 0.71 |

559 trades, 42% won. The monthly target was met in 50% of 108 months. The worst trade cost 1.76% of the account, more than the planned 1%, because prices can jump past a stop. All numbers are in `BACKTEST.json`.

**What this shows:** the system protects money. It does not beat the market.

## How we tried to prove ourselves wrong

- **No future data:** a test cuts the data at random days. The votes must stay the same.
- **Luck test:** we moved the votes of each factor to other dates, 500 times. The real system beats trend 50%, strength 73%, dip 83%, calm 80%, filing heartbeat 85%. Strong proof needs 95%, so **no factor is proven to add profit**. With all votes moved, the worst drop was bigger than ours in 99% of the runs.
- **Nine cut-offs:** fixed before the first run and all reported: 4.9% to 7.8% per year. Ours is the highest of the nine, so part of it can be luck. The middle one gives 6.1%.
- **Four designs:** after the first result we tried three corrections. All were worse, and we rejected them with a rule that we wrote before the runs.
- **Every run is in `runs.log`,** except the shuffled runs.
- **Sealed test:** 2023 to 2026. The rules and a prediction are saved in `SEAL.json` before the program downloads those years.

## Files

`settings.py` all rules | `data.py` download | `factors.py` the five votes | `backtest.py` the simulation | `experiments.py` fair comparisons | `seal.py` the sealed test | `report.py` numbers for the page | `web/` the demo page
