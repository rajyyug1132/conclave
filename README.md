# Conclave

*A conclave is a vote in a locked room. Here, five factors vote on each stock, and the test years stayed locked until the rules were frozen.*

A trading decision system for large US stocks. Each day, five factors vote **+1, 0 or -1**. The total decides: **buy, sell or stay out**. Every decision shows its reasons.

**Live demo:** https://conclave-votes.vercel.app

Dumroo Hackathon 2026, Problem 1. Historical data only, no real money.

**The story in short:** version 1 looked good on the years that we used to build it, and then failed its sealed test. We learned why, built version 2, froze it, and tested it one time on 87 stocks that we had never used. Version 2 is better than version 1 in all three new groups. It still earns less than buy and hold.

| 2023 to 2026, profit per year (worst drop) | Version 2 | Version 1 | Buy and hold | Buy and hold, same money invested |
|---|---|---|---|---|
| New stocks, group 1 | **9.1%** (7.1%) | 6.8% (11.6%) | 18.1% (18.6%) | 10.3% (11.0%) |
| New stocks, group 2 | **6.0%** (9.2%) | -0.4% (16.5%) | 14.4% (15.8%) | 9.2% (10.3%) |
| New stocks, group 3 | **12.8%** (21.3%) | 1.6% (16.3%) | 25.7% (35.2%) | 14.3% (20.7%) |

## Run it

```bash
pip install -r requirements.txt
python -m fivevotes fetch                    # about 1 minute, Yahoo Finance prices and SEC EDGAR filing dates
python -m fivevotes test                     # the backtest and the comparisons
python -m fivevotes explain BA 2020-02-28    # why did it decide this?
python -m fivevotes open                     # repeat the sealed test of version 1, some minutes
python -m fivevotes v2-open                  # the saved result of version 2 on the new stocks
python -m fivevotes v2-repeat                # download the 87 new stocks and run version 2 again
python -m pytest                             # needs no download
python -m http.server -d web                 # the demo page, with the saved numbers
python -m fivevotes report                   # calculate all numbers of the page again, after v2-repeat
```

## Version 1: the five factors

| Factor | +1 | -1 | Why we chose it |
|---|---|---|---|
| Trend | more than 2% above the 200-day average | more than 2% below | Long moves often continue, and it keeps us out of long falls |
| Strength | 6-month return in the top third | in the bottom third | Strong stocks often stay strong against the others; we skip the last month |
| Dip | fell more than one normal weekly move | rose more than one | It is better to buy after a small fall than after a jump |
| Calm | moves are smaller than its own normal | larger than its own normal | Big falls usually come when prices already move a lot |
| Filing heartbeat (our own) | no unplanned 8-K report for 30 days | many more than its own normal | Companies must report unplanned events to the SEC. A sudden burst can be a sign of trouble |

The filing heartbeat uses only the **date** of each report, and it counts from the next day. The idea came from earlier work with SEC filings. We did not reuse code from it.

## Version 1: trading rules (all in `fivevotes/settings.py`)

- **Entry:** +3 votes or more, at the next open. **Exit:** -1 vote or less, or a stop that starts 3 average daily ranges below the price and only moves up.
- **Size:** a planned loss of at most 1% of the account for each trade, at most 15% in one stock, at most 8 stocks, no borrowing.
- **Target:** 1% each month. We never add risk to reach it.
- **Limits:** after -3% in a month, no new buys until the next month. After -15% in total, sell all and wait 21 trading days.
- **Cost:** 0.1% for each buy and each sell.

## Version 1: results

| | Built on: 2014 to 2022 | | **Sealed test: 2023 to 2026** | |
|---|---|---|---|---|
| | Version 1 | Buy and hold | **Version 1** | **Buy and hold** |
| Profit per year | 7.7% | 11.4% | **5.2%** | **18.5%** |
| Worst drop | -13.3% | -34.2% | **-14.7%** | **-14.8%** |
| Sharpe | 0.71 | 0.71 | **0.46** | **1.35** |
| Trades, won | 560, 42% | | 306, 43% | |
| Months at the 1% target | 50% | 55% | 44% | 60% |
| Worst trade, share of the account | -1.76% | | -1.32% | |

**The system failed its real test.** On the first period it seemed to protect money. On the unseen period it made much less profit than buy and hold, with almost the same worst drop. We would not trade it. **[BACKTEST.md](BACKTEST.md)** shows the profit of each month and year, and the result against each target.

## Version 1: how we tried to prove ourselves wrong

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

A new download can change the numbers a little, because Yahoo rounds the prices differently each time. In our case, 3 of about 328,000 votes changed. The first period moved from 7.8% to 7.7%, but one other cut-off moved from 6.6% to 5.4%. In a later repeat, the design "votes decide sales" moved from 7.5% to 6.7%. The three groups of version 2 stayed the same. Small changes in the data can change which stocks the system holds.

## Version 2

The plan is in `V2_PLAN.md`, and we saved it before any result of version 2. The code is in `fivevotes/v2.py`.

**1. Test each factor alone.** Each month, we measured if stocks with a higher vote had a higher return in the next 21 trading days. Old stocks, 2014 to 2022 only. A t-value of about 2 is normal proof.

| Strength | Calm | Dip | Trend | Year high | Profit growth | Filing heartbeat | Share shrink | Steady | Serious filings |
|---|---|---|---|---|---|---|---|---|---|
| **+1.5** | **+1.3** | **+1.1** | **+0.9** | +0.4 | **+0.1** | 0.0 | -0.2 | -0.9 | -1.3 |

**Kept:** the five in bold. Year high is left out, because its votes are too similar to those of trend. No factor reaches 2, so the evidence is weak. Our own filing heartbeat did not pass.

**Profit growth** is the new factor from an unusual source, the numbers inside SEC reports. It compares the profit with one year before, inside the same report, from the day after the report became public. More than 10% up is +1, and more than 10% down is -1.

**2. Let the votes decide the sales.** Buy at +3, sell at 0. The stop does not move and is far away. Now more than 80% of the sales come from the votes. At most 12 stocks, 10% in each. No new buys after a 5% loss in a month, and sell all after a 20% total loss. In the test, the monthly limit was reached 0, 3 and 4 times in the three groups, and the total limit one time, in group 3. The system acts after a limit is reached, so the worst drop there was 21.3%, and the worst single trade lost 1.04% and not 1%.

**3. Test on new stocks.** We drew 87 names by a fixed random number from the S&P 500 members of January 2014. The rules were frozen and public before the download (`SEAL_V2.json`).

**What we predicted, and what happened:** less profit than buy and hold (correct, 3 of 3 groups), a smaller worst drop than buy and hold (correct, 3 of 3), and a better Sharpe than version 1 (correct, 3 of 3).

**What we do not claim**
- The votes are not proven to predict prices. Version 2 beats only 24% to 46% of the runs with votes on random dates.
- Part of the smaller drop comes from cash: about 40% of the money is not invested. Buy and hold with the same money invested has a similar drop and more profit.
- In 2014 to 2022, version 2 beats version 1 in two of the three new groups, and on the old stocks version 1 was better.
- This test is less blind than the first one, because we already knew how 2023 to 2026 went for the old stocks.
- 122 of the 470 possible names have no SEC id in the list that we used, and 11 drawn names had no full data. Many of those companies were bought or failed. Our groups contain only survivors, which helps all systems in the table.

## Files

The code folder is still called `fivevotes`, the first name of the project, so that the frozen code stays as it was.

`settings.py` all rules | `data.py` download | `factors.py` the five votes | `backtest.py` the simulation | `experiments.py` fair comparisons | `seal.py` the sealed test | `v2.py` version 2 | `report.py` numbers for the page | `web/` the demo page (plain HTML, CSS and JavaScript, one file in `web/js` for each page)
