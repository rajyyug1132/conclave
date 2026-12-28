# Conclave

*A conclave is a vote in a locked room. Here, five factors vote on each stock, and the test years stayed locked until the rules were frozen.*

A trading decision system for large US stocks. Each day, five factors vote **+1, 0 or -1**. The total decides: **buy, sell or stay out**. Every decision shows the five measured values and the reasons.

**Live demo:** https://conclave-votes.vercel.app

**Video (90 seconds):** https://conclave-votes.vercel.app/demo.mp4 ([older video of version 2](https://conclave-votes.vercel.app/demo-version-2.mp4)) · **One page:** https://conclave-votes.vercel.app/one-page.pdf

Dumroo Hackathon 2026, Problem 1. Historical data only, no real money.

![The first page of the demo](docs/dashboard.png)

## The result

**We have no proof that the votes can predict prices. The losses stayed inside our limit, also in the crash of 2008.**

We made three versions. Version 3 is the last one. We froze its rules, pushed them to GitHub, and then tested it **one time on 87 stocks that we had never used, in 2007 to 2013, with the crash of 2008**. We wrote the two pass lines before the test:

| Pass line | Result | |
|---|---|---|
| **Edge:** a better Sharpe than 95% of 1,642 runs with the votes moved to other dates | 86% | **did not pass** |
| **Risk:** a worst drop below 20% in all three groups | 15.2%, 16.3%, 14.9% | passed |

| 2007 to 2013 | | Profit per year | Worst drop | Fall in the crash¹ | Sharpe | Money in stocks |
|---|---|---|---|---|---|---|
| Group 1 | **Version 3** | **4.5%** | **15.2%** | **13.1%** | **0.58** | 40% |
| | Same factors, rules of version 2 | 7.2% | 17.2% | 14.7% | 0.75 | 49% |
| | Buy and hold | 7.8% | 65.0% | 64.6% | 0.42 | 100% |
| Group 2 | **Version 3** | **2.9%** | **16.3%** | **10.4%** | **0.44** | 40% |
| | Same factors, rules of version 2 | 4.5% | 20.3% | 13.7% | 0.52 | 54% |
| | Buy and hold | 9.5% | 52.0% | 50.7% | 0.51 | 100% |
| Group 3 | **Version 3** | **4.7%** | **14.9%** | **9.6%** | **0.57** | 47% |
| | Same factors, rules of version 2 | 6.5% | 17.4% | 10.1% | 0.68 | 56% |
| | Buy and hold | 7.9% | 52.0% | 50.2% | 0.45 | 100% |
| All, equal money | **Version 3** | **4.1%** | **15.1%** | **11.1%** | **0.57** | |
| | Same factors, rules of version 2 | 6.1% | 17.7% | 12.9% | 0.69 | |
| | Buy and hold | 8.4% | 55.6% | 55.2% | 0.46 | |

¹ From the highest close of the S&P 500 index on 9 October 2007 to its lowest close on 9 March 2009.

**What went wrong**

- **It made less profit than buy and hold** in all three groups. It missed the recovery: in 2009, buy and hold made 20% to 43%, and version 3 made 2% to 4%. It held about 8 stocks each day, but a new position was only 2% of the account, because prices moved a lot and the size was cut in half.
- **The new limits did not make a better system.** The same factors with the rules of version 2 made more profit and had a better Sharpe in all three groups. We do not go back to those rules, because we would choose with knowledge of the answer.
- **No factor helped in all three groups.** Strength made the result worse in all three.
- **Only companies that still exist are in the test.** Lehman Brothers and Washington Mutual, for example, are missing. So 2008 looks better than it was, for all rows.
- **One of our five predictions was wrong.** We expected almost the same Sharpe as with the rules of version 2.

**What went right.** In the crash, version 3 lost 10% to 13%, and buy and hold lost 50% to 65%. A part of this comes only from the cash: buy and hold with the same share of the money in stocks lost 23% to 32%. The rest comes from when the system held stocks, and which ones. On 10 October 2008, no stock had a buy vote, and the three accounts held 2 stocks in total. But we cannot prove that this is skill: version 3 has a smaller worst drop than 85% of the runs with moved votes, and proof needs 95%.

**All three versions, each tested one time after the freeze**

| | Version 1 | Version 2 | **Version 3** |
|---|---|---|---|
| Test | 29 large stocks, 2023 to 2026 | 87 new stocks, 2023 to 2026 | 87 new stocks, 2007 to 2013 |
| Profit per year (buy and hold) | 5.2% (18.5%) | 9.4% (19.7%) | **4.1% (8.4%)** |
| Worst drop (buy and hold) | 14.7% (14.8%) | 8.8% (18.7%) | **15.1% (55.6%)** |
| Sharpe (buy and hold) | 0.46 (1.35) | 1.05 (1.20) | **0.57 (0.46)** |
| Better Sharpe than this share of random runs² | 4% | 56%, 19% and 34% | **86%** |
| In one sentence | It failed | Less risk, but not better paid for it | It limited the losses, with no proof of an edge |

² Proof needs 95%. For version 1, each factor moves by a different time. For versions 2 and 3, all five votes move together, which is fairer. Version 2 has one number for each group. We would not trade any of the three.

## Where to find each part

| Part | Where |
|---|---|
| Decision system and factors | [How version 3 decides](#how-version-3-decides), `fivevotes/factors.py`, `fivevotes/v3.py`, and the "Decisions" page of the demo. [BACKTEST.md](BACKTEST.md) shows why we chose each factor, one source for each, and if it helped |
| Backtest | [BACKTEST.md](BACKTEST.md): the comparison, predictions, targets, luck tests, costs, each limit that acted, each year. `trades_v3.csv` and `trades_v2.csv`: all 867 and 509 trades with their five values and votes |
| Code | [Files](#files), and 46 tests in `tests/` that need no download |
| Risk rules | [Risk limits of version 3](#risk-limits-of-version-3), with the worst result for each limit |
| Limits, and the AI log | [ONE_PAGE.md](ONE_PAGE.md) |
| Choices that we made alone | [ASSUMPTIONS.md](ASSUMPTIONS.md) |

## How version 3 decides

| Factor | +1 | -1 |
|---|---|---|
| Trend | more than 2% above the 200-day average | more than 2% below |
| Strength | 6-month return in the top third of the group (without the last month) | in the bottom third |
| Dip | the price fell more than one normal weekly move | rose more than one |
| Calm | price moves are smaller than normal for that stock | larger than normal |
| **Filing heartbeat** (our own factor) | no unplanned SEC report (8-K) in 30 days | 2 or more, and far above the normal rate of that company |

All other cases are 0. All votes have the same weight. The system decides after the close and trades at the next open.

- **Buy** at +3 or more. **Sell** at 0 or less. For example, three votes for and one against is +2, and that is not enough to buy. If votes are equal, the stock with the higher strength rank goes first.
- **See why.** `python -m fivevotes explain AAPL 2008-10-10` prints the five values, the levels and the votes. The "Decisions" page shows the same for each stock and day. If a stock had a buy vote and was not bought, the page says why.
- An SEC report counts from the day after its filing date, so we never use it too early.
- **Where the heartbeat came from.** The AI assistant proposed it in its first plan, and named no source. One day later, we found a close idea in a paper from 2017. [BACKTEST.md](BACKTEST.md) has the details.

## Risk limits of version 3

| Rule | Worst result: group 1, 2, 3 | What it did |
|---|---|---|
| One trade loses at most 1% of the account, with both costs. The stop is fixed, 8 average daily ranges below the buy price | 1.09%, 1.00%, 1.05% | the stop acted 26, 18 and 14 times |
| At most 10% in one stock at a buy. Above 12% at the close, sell back to 10% | 10.7%, 11.2%, 11.1% | the sale never acted |
| At most 25% in one sector at a buy. Above 30% at the close, sell back to 25% | 25.2%, 25.4%, 25.5% | the sale never acted |
| No new buys for the rest of the month after a 5% loss | 6.8%, 7.0%, 6.4% | acted 4, 2 and 3 times |
| 10% below the highest value: new buys are half size | | started 13, 16 and 16 times |
| 20% below the highest value: sell all, and stay out until the end. The highest value never resets | 15.2%, 16.3%, 14.9% | never acted |

At most 12 stocks. No borrowing and no short selling. Each buy and each sell costs 0.1%, for commission and slippage together. The system acts after a limit is reached, so a loss can go past it: a price can jump past a stop, and the month limit does not sell.

**Three rules never acted in this test:** the two partial sales and the 20% limit. So the test says nothing about them. **Half size cost the most profit** (2% to 3% per year in groups 1 and 3), and it kept group 2 above the 20% limit. [BACKTEST.md](BACKTEST.md) shows the result without each limit.

## Can you check that we did not cheat?

- **The freeze of version 3 is public.** `SEAL_V3.json` has the hash of the rules, the plan and the list of names. We pushed it at 04:58:54 UTC on 28 December 2026 ([public activity of the repository](https://github.com/rajyyug1132/conclave/activity), commit `8758cb5`). The download started after that, and the test at 05:02:15 UTC. The result came with the next push.
- **The plan came first.** [V3_PLAN.md](V3_PLAN.md) has the rules, five predictions, the luck test and the pass lines. We did not change them after the result.
- **What was not blind.** A reviewer (another AI session) tried the rules of version 3 on 2014 to 2026 first, and counted which companies have full prices for 2005 to 2013. It calculated no result for the test years. But we and the AI know that 2008 was a crash.
- **For versions 1 and 2, you cannot check the times.** The first push to GitHub came after both sealed tests (created at 16:06 UTC on 27 December). We published each seal on Vercel before the download: 15:09:07 UTC for version 1 (first run at 15:10:26) and 15:42:34 UTC for version 2 (download from 15:42:39). Those two pages need our login. We can show them in the live call.
- **If a frozen file changes,** the program refuses to run that test, and `tests/test_seal.py` fails. `settings.py`, `factors.py`, `backtest.py`, `experiments.py`, `v2.py`, `v3.py` and `v3_open.py` are frozen. So we do not change their style either. The seals do not cover `data.py`, which downloads the prices.
- **No future data.** A test cuts the data at random days, and the votes must stay the same. All 867 buys of version 3 and all 509 buys of version 2 happened at the open of the trading day after the decision, and the report stops if one did not.
- **A second simulator.** `tests/second_simulator.py` is written only from the text of `V3_PLAN.md`. It gives the same account value on each day.
- **The log.** `runs.log` has the backtest runs that we used to build, choose and report versions 1 and 2. It does not have the scores of single factors (`v2-factors` prints them), the shuffled runs, the runs that only draw the page, repeats in a clean copy, and version 3.
- **Small changes between downloads.** Yahoo rounds the prices a little differently each time (at most 0.00015% between our downloads for version 3). That can change a vote when two stocks are almost equal. In both of our repeats, the same strength vote changed on 7 June 2012 (SSP). One sale did not happen, and some later trades of group 2 changed: 295 trades and not 296, a Sharpe of 0.43 and not 0.44, and the same profit of 2.9% per year. **So you will probably see 0.43.** Both pass lines had the same result. The groups of version 2 stayed the same. In version 1, the first period moved between 7.7% and 7.8% per year, and some variants that we did not choose moved more, for example +4/-2 from 5.4% to 6.6%.

## Run it

Python 3.12 or newer. We used 3.13.

```bash
pip install -r requirements.txt
python -m fivevotes all                      # everything: download, sealed tests again, reports, tests (about 17 minutes)
```

`all` writes the reports again with new downloads. It downloads about 240 stocks, and shows nothing for some minutes. A few numbers can change in the last digit (see "Small changes between downloads" above).

Or one step at a time:

```bash
python -m pytest                             # 46 tests, no download
python -m http.server -d web                 # the demo page, with the saved numbers

python -m fivevotes fetch                    # Yahoo Finance prices and SEC EDGAR filing dates, about 1.5 minutes
python -m fivevotes v3-open                  # the saved result of version 3
python -m fivevotes v3-repeat                # download the stocks of 2007 to 2013, run version 3 again, about 6 minutes
python -m fivevotes v2-open                  # the saved result of version 2
python -m fivevotes v2-repeat                # download the 87 stocks, run version 2 again, about 3 minutes
python -m fivevotes v3-check                 # version 3 on the years that we already knew, after v2-repeat
python -m fivevotes explain AAPL 2008-10-10  # why did the system decide this? After fetch, v2-repeat or v3-repeat
python -m fivevotes test                     # version 1 and its comparisons, 2014 to 2022
python -m fivevotes open                     # repeat the sealed test of version 1, about 3 minutes
python -m fivevotes v2-factors               # the score of each of the ten factors
python -m fivevotes extra-factors            # the score of volume and market regime
python -m fivevotes audit                    # the known weak points of version 2, after v2-repeat, about 1 minute
python -m fivevotes report                   # write all reports and the page data, after fetch, v2-repeat and v3-repeat
```

## Version 2: less risk, but not better paid for it

We froze it and tested it **one time on 87 stocks that we had never used**, in three groups, on 2023 to 2026.

| 2023 to 2026 | | Profit per year | Volatility | Worst drop | Worst month | Sharpe | Money in stocks |
|---|---|---|---|---|---|---|---|
| Group 1 | **Version 2** | **9.1%** | **8.2%** | **7.1%** | **3.7%** | **1.10** | 57% |
| | Buy and hold | 18.1% | 14.8% | 18.6% | 6.0% | 1.22 | 100% |
| | Version 1 | 6.8% | 13.0% | 11.6% | 7.0% | 0.57 | 81% |
| Group 2 | **Version 2** | **6.0%** | **8.4%** | **9.2%** | **4.6%** | **0.73** | 64% |
| | Buy and hold | 14.4% | 13.9% | 15.8% | 5.7% | 1.05 | 100% |
| | Version 1 | -0.4% | 12.3% | 16.5% | 6.7% | 0.03 | 80% |
| Group 3 | **Version 2** | **12.8%** | **15.8%** | **21.3%** | **6.4%** | **0.84** | 55% |
| | Buy and hold | 25.7% | 24.2% | 35.2% | 8.8% | 1.08 | 100% |
| | Version 1 | 1.6% | 13.4% | 16.3% | 7.5% | 0.19 | 73% |

- **It was not better paid for its risk.** The Sharpe is lower than that of buy and hold in all three groups. About 40% of the money stayed in cash. The cash missed a strong market, and it also missed the falls.
- **Group 3 depends on two trades.** 2 of its 169 trades (WDC and STX) made 92% of its profit, and the two stocks together grew to 52% of the account. Without them, version 2 makes 1.7% per year in group 3, and buy and hold makes 13.4%. This is the reason for the stock and sector limits of version 3.
- **The total limit was not a floor.** In group 3 the drop was 20.9% at the close of 15 September 2026. The system sold all at the next open, waited 21 trading days, started again with a new 20%, and then reached the worst drop of 21.3% on 20 November. In version 3, the system stays out until the end.
- **The factors are different.** In place of the filing heartbeat, version 2 has **profit growth**: the last SEC report shows more than 10% more profit than one year before (+1), or more than 10% less (-1). A yearly report (10-K) compares one full year with the year before, and a quarterly report (10-Q) compares one quarter with the same quarter of the year before. Both numbers come from the same report.
- **Its limits:** 1% of the account at risk in each trade (without the cost), at most 12 stocks with 10% in each at the buy, no new buys after a 5% loss in a month, and sell all after a 20% drop.

[EARLIER_VERSIONS.md](EARLIER_VERSIONS.md) has the ten factors that we tested, how we chose five, the predictions, and all known weak points of version 2.

## Version 1: it failed

Version 1 has the same five factors as version 3, with other rules: sell at -1, a stop that moves up, at most 8 stocks with 15% in each. On the years that we used to build it, it seemed to protect money. On the unseen years, it did not.

| 29 large stocks | Built on: 2014 to 2022 | | **Sealed test: 2023 to 2026** | |
|---|---|---|---|---|
| | Version 1 | Buy and hold | **Version 1** | **Buy and hold** |
| Profit per year | 7.7% | 11.4% | **5.2%** | **18.5%** |
| Worst drop | 13.3% | 34.2% | **14.7%** | **14.8%** |
| Sharpe | 0.71 | 0.71 | **0.46** | **1.35** |

The warning was already there: none of its five factors passed the luck test. [EARLIER_VERSIONS.md](EARLIER_VERSIONS.md) has the nine cut-offs, the four designs and the costs.

## Files

| File | Job |
|---|---|
| `settings.py` | all rules of version 1, in one place |
| `data.py` | download and load prices and SEC filing dates |
| `factors.py` | the five votes of version 1, also used by version 3 |
| `backtest.py` | the day-by-day simulation of versions 1 and 2, with stops and limits |
| `experiments.py` | fair comparisons, random dates, and the numbers |
| `seal.py` | the sealed test of version 1 |
| `v2.py` | version 2: ten factors, the choice, the new stocks, the test |
| `v3.py` | version 3: the votes, the limits and the simulation |
| `v3_open.py` | the stocks of 2007 to 2013, the seal, the one test and the luck test |
| `values.py` | the measured value behind each vote |
| `analysis.py` | costs, turnover, volatility, limits, and why a buy vote did not buy |
| `audit.py` | the known weak points of version 2 in numbers |
| `extra.py` | volume and market regime, tested alone |
| `chart.py` | the charts in `BACKTEST.md` |
| `report.py`, `report_v3.py` | run all comparisons and write `BACKTEST.md` |
| `page.py` | writes the data of the demo page, `trades_v2.csv` and `trades_v3.csv` |
| `__main__.py` | the commands |
| `web/` | the demo page: plain HTML, CSS and JavaScript, one file in `web/js` for each page |

The code folder is still called `fivevotes`, the first name of the project, so that the frozen code stays as it was. Check the style with `ruff check .` (the rules are in `pyproject.toml`).
