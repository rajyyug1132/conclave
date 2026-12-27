# Conclave

*A conclave is a vote in a locked room. Here, five factors vote on each stock, and the test years stayed locked until the rules were frozen.*

A trading decision system for large US stocks. Each day, five factors vote **+1, 0 or -1**. The total decides: **buy, sell or stay out**. Every decision shows its reasons.

**Live demo:** https://conclave-votes.vercel.app

Dumroo Hackathon 2026, Problem 1. Historical data only, no real money.

![The first page of the demo](docs/dashboard.png)

## The result

Version 1 looked good on the years that we used to build it, and then **failed** its sealed test. We learned why, built version 2, froze it, and tested it **one time on 87 stocks that we had never used**, in three groups.

| 2023 to 2026 | | Profit per year | Worst drop | Worst month | Sharpe | Money in stocks |
|---|---|---|---|---|---|---|
| Group 1 | **Version 2** | **9.1%** | **7.1%** | **3.7%** | **1.10** | 57% |
| | Buy and hold | 18.1% | 18.6% | 6.0% | 1.22 | 100% |
| | Version 1 | 6.8% | 11.6% | 7.0% | 0.57 | 81% |
| Group 2 | **Version 2** | **6.0%** | **9.2%** | **4.6%** | **0.73** | 64% |
| | Buy and hold | 14.4% | 15.8% | 5.7% | 1.05 | 100% |
| | Version 1 | -0.4% | 16.5% | 6.7% | 0.03 | 80% |
| Group 3 | **Version 2** | **12.8%** | **21.3%** | **6.4%** | **0.84** | 55% |
| | Buy and hold | 25.7% | 35.2% | 8.8% | 1.08 | 100% |
| | Version 1 | 1.6% | 16.3% | 7.5% | 0.19 | 73% |

**Why it earns less than buy and hold.** The risk rules keep each position small: one trade can lose about 1% of the account, so a position is 5% to 6% of the money. About 40% of the money stayed in cash. The cash missed a strong market, and it also missed the falls. We gave up profit, and we got a smaller worst drop and a smaller worst month in all three groups.

**What this does not mean.** The Sharpe is lower than that of buy and hold in all three groups. So version 2 took less risk, but it was **not better paid for its risk**. The votes are not proven to predict prices, and we would not trade this system.

## Where to find each part

| Part | Where |
|---|---|
| Decision system and factors | [How version 2 decides](#how-version-2-decides), `fivevotes/factors.py`, `fivevotes/v2.py`, and the "Decisions" page of the demo |
| Backtest | [BACKTEST.md](BACKTEST.md) has each year, each month and each target. `trades_v2.csv` has all 509 trades with their votes |
| Code | [Files](#files), and 14 tests in `tests/` that need no download |
| Risk rules | [Risk limits](#risk-limits), with the worst result for each limit |
| Limits, and the AI log | [ONE_PAGE.md](ONE_PAGE.md) |

## How version 2 decides

| Factor | +1 | -1 |
|---|---|---|
| Strength | 6-month return in the top third of the group (without the last month) | in the bottom third |
| Calm | price moves are smaller than normal for that stock | larger than normal |
| Dip | the price fell more than one normal weekly move | rose more than one |
| Trend | more than 2% above the 200-day average | more than 2% below |
| Profit growth | the last SEC report shows more than 10% more profit than one year before | more than 10% less |

All other cases are 0. All votes have the same weight. The system decides after the close and trades at the next open.

- **Buy** at +3 or more. **Sell** at 0 or less. For example, three votes for and one against is +2, and that is not enough to buy.
- An SEC report counts from the day after it became public, so we never use it too early.

## Risk limits

| Rule | Limit | Worst result: group 1, 2, 3 | What it did |
|---|---|---|---|
| Loss on one trade | 1% of the account | 1.02%, 1.03%, 1.04% | sets the position size and the stop |
| Loss in one month | 5% | 3.7%, 4.6%, 6.4% | stopped new buys 0, 3 and 4 times |
| Total drop | 20% | 7.1%, 9.2%, 21.3% | sold all 0, 0 and 1 time, then waited 21 trading days |
| Size | 12 stocks, 10% in each | 12 stocks | |

The system acts after a limit is reached, so a loss can go a little past it. That is why the worst drop of group 3 is 21.3% and not 20%. The monthly limit counts from the end of the last month, so it can stop new buys in a month that ends with a smaller loss. No borrowing and no short selling. Each buy and each sell costs 0.1%.

## Run it

Python 3.12 or newer. We used 3.13.

```bash
pip install -r requirements.txt
python -m pytest                             # 14 tests, no download
python -m http.server -d web                 # the demo page, with the saved numbers

python -m fivevotes fetch                    # Yahoo Finance prices and SEC EDGAR filing dates, about 1.5 minutes
python -m fivevotes test                     # version 1 and its comparisons, 2014 to 2022
python -m fivevotes explain BA 2020-02-28    # why did version 1 decide this?
python -m fivevotes open                     # repeat the sealed test of version 1, about 3 minutes
python -m fivevotes v2-factors               # the score of each of the ten factors
python -m fivevotes v2-open                  # the saved result of version 2
python -m fivevotes v2-repeat                # download the 87 stocks, run version 2 again, about 3 minutes
python -m fivevotes report                   # write all reports and the page data again, after v2-repeat
```

## How we built version 2

The plan is in `V2_PLAN.md`, and we saved it before any result of version 2.

**1. Test each factor alone.** Each month, we measured if stocks with a higher vote had a higher return in the next 21 trading days. Old stocks, 2014 to 2022 only. A t-value of about 2 is normal proof.

| Strength | Calm | Dip | Trend | Year high | Profit growth | Filing heartbeat | Share shrink | Steady | Serious filings |
|---|---|---|---|---|---|---|---|---|---|
| **+1.5** | **+1.3** | **+1.1** | **+0.9** | +0.4 | **+0.1** | 0.0 | -0.2 | -0.9 | -1.3 |

**Kept:** the five in bold. Year high is left out, because its votes are too similar to those of trend. **No factor reaches 2, so the evidence is weak.** Our filing heartbeat did not pass.

**2. Let the votes decide the sales.** In version 1, a moving stop made more than 90% of the sales. In version 2, the stop does not move and is far away, and the votes made 84% to 92% of the sales.

**3. Test on new stocks.** We drew 87 names by a fixed random number from the S&P 500 members of January 2014 (the list of 23 December 2013). The rules were frozen before the download (`SEAL_V2.json`).

**What we predicted, and what happened:** less profit than buy and hold (correct, 3 of 3 groups), a smaller worst drop than buy and hold (correct, 3 of 3), and a better Sharpe than version 1 (correct, 3 of 3).

**What we do not claim**

- **The votes are not proven.** Version 2 has a better Sharpe than only 24% to 46% of 500 runs with votes on random dates. Proof needs 95%.
- **The smaller falls do not come from good timing.** In groups 1, 2 and 3, 22%, 56% and 99.8% of the random runs had a smaller worst drop than version 2. Buy and hold with the same share of the money in stocks had similar drops (11.0%, 10.3%, 20.7%), more profit, and a smaller worst month.
- In 2014 to 2022, version 2 beats version 1 in two of the three new groups, and on the old stocks version 1 was better.
- This test is less blind than the first one, because we already knew how 2023 to 2026 went for the old stocks.
- 122 of the 470 possible names have no SEC id in the list that we used, and 11 drawn names had no full data. Many of those companies were bought or failed. Our groups contain only survivors, which helps all systems in the table.

## Version 1, and why it failed

**Five factors:** trend, strength, dip and calm as above, and our own **filing heartbeat**. It counts the unplanned 8-K reports of a company in 30 days: none is +1, and many more than normal is -1. **Rules:** buy at +3, sell at -1, and a stop that starts 3 average daily ranges below the price and only moves up. At most 8 stocks, 15% in each. No new buys after a 3% loss in a month, and sell all after a 15% total loss.

| | Built on: 2014 to 2022 | | **Sealed test: 2023 to 2026** | |
|---|---|---|---|---|
| 29 large stocks | Version 1 | Buy and hold | **Version 1** | **Buy and hold** |
| Profit per year | 7.7% | 11.4% | **5.2%** | **18.5%** |
| Worst drop | 13.3% | 34.2% | **14.7%** | **14.8%** |
| Sharpe | 0.71 | 0.71 | **0.46** | **1.35** |
| Trades, won | 560, 42% | | 306, 43% | |
| Months at the 1% target | 50% | 55% | 44% | 60% |

**On the first period it seemed to protect money. On the unseen period it did not.** The warning was already there: none of the five factors passed the luck test.

| Runs with votes on random dates that version 1 beats | Trend | Strength | Dip | Calm | Heartbeat | All five | All five, worst drop |
|---|---|---|---|---|---|---|---|
| 2014 to 2022 | 50% | 73% | 83% | 80% | 85% | 74% | 99% |
| 2023 to 2026 | 27% | 10% | 18% | 27% | 19% | 4% | 27% |

- **Nine cut-offs,** fixed before the first run. First period: 4.9% to 7.7% per year. Sealed period: 2.5% to 10.2%. None of them beats buy and hold.
- **Four designs.** After the first result we tried three corrections. All had a lower Sharpe, so we rejected them with a rule that we wrote before the runs. In the sealed period, one rejected design ("votes decide sales") made 13.0% per year. That is still below buy and hold, and we did not switch to it, because that would be a choice with knowledge of the answer.
- **Cost.** In the sealed period: 6.2% per year with 0.05% cost, 5.2% with 0.1%, and 4.3% with 0.2%.

## Can you trust the tests?

- **The seal.** The rules and the predictions were frozen first (`SEAL.json`, `SEAL_V2.json`). If a frozen file changes, the program refuses to run the sealed test, and `tests/test_seal.py` fails.
- **`fivevotes/v2.py` is intentionally frozen** to preserve the integrity of the sealed backtest. The same is true for `settings.py`, `factors.py`, `backtest.py` and `experiments.py`. So we do not change their style either.
- **The time of the seal.** We published each seal on Vercel before the download: 15:09:07 UTC for version 1 (first sealed run at 15:10:26) and 15:42:34 UTC for version 2 (download from 15:42:39), on 27 December 2026. Those two pages need our login, so you cannot check the time yourself. We can show it in the live call.
- **No future data.** A test cuts the data at random days, and the votes must stay the same.
- **The log.** `runs.log` has the runs that we used to build, choose and report the rules. It does not have the shuffled runs, the runs that only draw the page, and repeats in a clean copy.
- **Small changes between downloads.** Yahoo rounds the prices a little differently each time. In one repeat, the first period of version 1 moved from 7.8% to 7.7%, and the design "votes decide sales" moved from 7.5% to 6.7%. The three groups of version 2 stayed the same.

## Files

| File | Job |
|---|---|
| `settings.py` | all rules of version 1, in one place |
| `data.py` | download and load prices and SEC filing dates |
| `factors.py` | the five votes of version 1 |
| `backtest.py` | the day-by-day simulation, with stops and limits |
| `experiments.py` | fair comparisons, random dates, and the numbers |
| `seal.py` | the sealed test of version 1 |
| `v2.py` | version 2: ten factors, the choice, the new stocks, the test |
| `report.py` | runs all tests and writes `BACKTEST.md` and `BACKTEST.json` |
| `page.py` | writes the data of the demo page and `trades_v2.csv` |
| `web/` | the demo page: plain HTML, CSS and JavaScript, one file in `web/js` for each page |

The code folder is still called `fivevotes`, the first name of the project, so that the frozen code stays as it was. Check the style with `ruff check .` (the rules are in `pyproject.toml`).
