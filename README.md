# Five Votes

A trading decision system for 29 large US stocks. Each day, five factors vote **+1, 0 or -1**. The total decides: **buy, sell or stay out**. Every decision shows its reasons.

Dumroo Hackathon 2026, Problem 1. Historical data only, no real money.

## Run it

```bash
pip install -r requirements.txt
python -m fivevotes fetch                    # about 1 minute, Yahoo Finance prices and SEC EDGAR filing dates
python -m fivevotes test                     # the backtest and the comparisons
python -m fivevotes explain BA 2020-02-28    # why did it decide this?
python -m pytest                             # needs no download
python -m fivevotes report && python -m http.server -d web    # the demo page, about 5 minutes
```

## The five factors

| Factor | +1 | -1 | Why we chose it |
|---|---|---|---|
| Trend | more than 2% above the 200-day average | more than 2% below | Long moves often continue, and it keeps us out of long falls |
| Strength | 6-month return in the top third | in the bottom third | Strong stocks often stay strong against the others; we skip the last month |
| Dip | fell more than one normal weekly move | rose more than one | It is better to buy after a small fall than after a jump |
| Calm | moves are smaller than its own normal | larger than its own normal | Big falls usually come when prices already move a lot |
| Filing heartbeat (our own) | no unplanned 8-K report for 30 days | many more than its own normal | Companies must report unplanned events to the SEC. A sudden burst can be a sign of trouble |

The filing heartbeat uses only the **date** of each report, and it counts from the next day. The idea came from earlier work with SEC filings. We did not reuse code from it.

## Trading rules (all in `fivevotes/settings.py`)

- **Entry:** +3 votes or more, at the next open. **Exit:** -1 vote or less, or a stop that starts 3 average daily ranges below the price and only moves up.
- **Size:** a planned loss of at most 1% of the account for each trade, at most 15% in one stock, at most 8 stocks, no borrowing.
- **Target:** 1% each month. We never add risk to reach it.
- **Limits:** after -3% in a month, no new buys until the next month. After -15% in total, sell all and wait 21 trading days.
- **Cost:** 0.1% for each buy and each sell.

## Results

| | Built on: 2014 to 2022 | | **Sealed test: 2023 to 2026** | |
|---|---|---|---|---|
| | Five Votes | Buy and hold | **Five Votes** | **Buy and hold** |
| Profit per year | 7.7% | 11.4% | **5.2%** | **18.5%** |
| Worst drop | -13.3% | -34.2% | **-14.7%** | **-14.8%** |
| Sharpe | 0.71 | 0.71 | **0.46** | **1.35** |
| Trades, won | 560, 42% | | 306, 43% | |
| Months at the 1% target | 50% | 55% | 44% | 60% |
| Worst trade, share of the account | -1.76% | | -1.32% | |

**The system failed its real test.** On the first period it seemed to protect money. On the unseen period it made much less profit than buy and hold, with almost the same worst drop. We would not trade it. **[BACKTEST.md](BACKTEST.md)** shows the profit of each month and year, and the result against each target.

## How we tried to prove ourselves wrong

- **Sealed test.** The program did not download 2023 to 2026 until the rules and three predictions were frozen in `SEAL.json`. We published the seal on Vercel before we opened it. If the rules change, the program refuses to run the test.
- **Luck test.** We moved the votes to other dates, 500 times for each factor. This table shows how many of those runs the real system beats. Strong proof needs 95%.

| | Trend | Strength | Dip | Calm | Heartbeat | All five | All five, worst drop |
|---|---|---|---|---|---|---|---|
| 2014 to 2022 | 50% | 73% | 83% | 80% | 85% | 74% | 99% |
| 2023 to 2026 | 27% | 10% | 18% | 27% | 19% | 4% | 27% |

- **Nine cut-offs,** fixed before the first run. First period: 4.9% to 7.7% per year. Sealed period: 2.5% to 10.2%. None of them beats buy and hold.
- **Four designs.** After the first result we tried three corrections. All had a lower Sharpe, so we rejected them with a rule that we wrote before the runs. In the sealed period, one rejected design ("votes decide sales") made 13.0% per year. That is still below buy and hold, and we do not switch to it now, because that would be a choice with knowledge of the answer.
- **Cost.** In the sealed period: 6.2% per year with 0.05% cost, 5.2% with 0.1%, and 4.3% with 0.2%.
- **No future data.** A test cuts the data at random days. The votes must stay the same.
- **Every run is in `runs.log`,** except the shuffled runs.

A new download can change the numbers a little, because Yahoo rounds the prices differently each time. In our case, 3 of about 328,000 votes changed. The first period moved from 7.8% to 7.7%, but one other cut-off moved from 6.6% to 5.4%. Small changes in the data can change which stocks the system holds.

## Files

`settings.py` all rules | `data.py` download | `factors.py` the five votes | `backtest.py` the simulation | `experiments.py` fair comparisons | `seal.py` the sealed test | `report.py` numbers for the page | `web/` the demo page
