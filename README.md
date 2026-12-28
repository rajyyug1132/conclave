# Conclave

*A conclave is a vote in a locked room. Here, five factors vote on each stock, and the test years stayed locked until the rules were frozen.*

A trading decision system for large US stocks. Each day, five factors vote **+1, 0 or -1**. The total decides: **buy, sell or stay out**. Every decision shows the five measured values and the reasons.

**Live demo:** https://conclave-votes.vercel.app

**Video (under 2 minutes):** https://conclave-votes.vercel.app/demo.mp4 · **One page:** https://conclave-votes.vercel.app/one-page.pdf

Dumroo Hackathon 2026, Problem 1. Historical data only, no real money.

![The first page of the demo](docs/dashboard.png)

## The result

Version 1 looked good on the years that we used to build it, and then **failed** its sealed test. We learned why, built version 2, froze it, and tested it **one time on 87 stocks that we had never used**, in three groups.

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

**Why it earns less than buy and hold.** The risk rules keep each position small: one trade can lose about 1% of the account, so a position is 5% to 6% of the money. About 40% of the money stayed in cash. The cash missed a strong market, and it also missed the falls. We gave up profit, and we got a smaller worst drop and a smaller worst month in all three groups.

**All three groups together,** with equal money in each: version 2 made 9.4% per year with a worst drop of 8.8%. Buy and hold made 19.7% with 18.7%.

**Group 3 depends on two trades.** 2 of its 169 trades (WDC and STX) made 92% of its profit. Without these two stocks, version 2 makes 1.7% per year in group 3, and buy and hold makes 13.4%.

**What this does not mean.** The Sharpe is lower than that of buy and hold in all three groups. So version 2 took less risk, but it was **not better paid for its risk**. The votes are not proven to predict prices, and we would not trade this system.

## Where to find each part

| Part | Where |
|---|---|
| Decision system and factors | [How version 2 decides](#how-version-2-decides), `fivevotes/factors.py`, `fivevotes/v2.py`, and the "Decisions" page of the demo |
| Backtest | [BACKTEST.md](BACKTEST.md): the comparison, the targets, if each factor helped, luck tests, costs, each limit that acted, each year and month. `trades_v2.csv`: all 509 trades with their five values and votes |
| Code | [Files](#files), and 23 tests in `tests/` that need no download |
| Risk rules | [Risk limits](#risk-limits), with the worst result for each limit |
| Limits, and the AI log | [ONE_PAGE.md](ONE_PAGE.md) |
| Choices that we made alone | [ASSUMPTIONS.md](ASSUMPTIONS.md) |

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
- **See why.** `python -m fivevotes explain COF 2026-12-11` prints the five values, the levels and the votes. The "Decisions" page shows the same for each stock and day. If a stock had a buy vote and was not bought, the page says why.
- Profit growth compares one full year with the year before in a yearly report (10-K), and one quarter with the same quarter of the year before in a quarterly report (10-Q). Both numbers come from the same report.
- An SEC report counts from the day after it became public, so we never use it too early.

## Risk limits

| Rule | Limit | Worst result: group 1, 2, 3 | What it did |
|---|---|---|---|
| Loss on one trade | 1% of the account | 1.02%, 1.03%, 1.04% | the stop acted 5, 9 and 6 times |
| Loss in one month, before a stop of new buys | 5% | 3.7%, 4.6%, 6.4% | stopped new buys 0, 3 and 4 times |
| Total drop, before a restart | 20% | 7.1%, 9.2%, 21.3% | sold all 0, 0 and 1 time, waited 21 trading days, and then started again with a new 20% |
| Size when we buy | 12 stocks, 10% in each | 12 stocks; the largest position grew to 11%, 17% and 32% | nothing: the limit acts only at the buy |

The system acts after a limit is reached, so a loss can go past it. **The total limit is not a floor.** In group 3 the drop was 20.9% at the close of 15 September 2026. The system sold all at the next open, waited, bought again, and then reached the worst drop of 21.3% on 20 November. After each restart, the system can lose 20% again. The month limit stops new buys, but it does not sell: one month in group 3 ended at -6.4%. The monthly limit counts from the end of the last month, so it can stop new buys in a month that ends with a smaller loss. No borrowing and no short selling. Each buy and each sell costs 0.1%, for commission and slippage together. [BACKTEST.md](BACKTEST.md) has each day when a limit or a stop acted.

## Run it

Python 3.12 or newer. We used 3.13.

```bash
pip install -r requirements.txt
python -m fivevotes all                      # everything: download, sealed tests again, reports, tests (about 11 minutes)
```

`all` writes the reports again with new downloads. Yahoo rounds a little differently each time, so the first period of version 1 can change by about one trade. `v2-repeat` downloads about 100 stocks and shows nothing for some minutes.

Or one step at a time:

```bash
python -m pytest                             # 23 tests, no download
python -m http.server -d web                 # the demo page, with the saved numbers

python -m fivevotes fetch                    # Yahoo Finance prices and SEC EDGAR filing dates, about 1.5 minutes
python -m fivevotes test                     # version 1 and its comparisons, 2014 to 2022
python -m fivevotes explain BA 2020-02-28    # why did the system decide this?
python -m fivevotes open                     # repeat the sealed test of version 1, about 3 minutes
python -m fivevotes v2-factors               # the score of each of the ten factors
python -m fivevotes extra-factors            # the score of volume and market regime
python -m fivevotes v2-open                  # the saved result of version 2
python -m fivevotes v2-repeat                # download the 87 stocks, run version 2 again, about 3 minutes
python -m fivevotes audit                    # the known weak points in numbers, after v2-repeat, about 1 minute
python -m fivevotes report                   # write all reports and the page data again, after v2-repeat
```

## How we built version 2

The plan is in `V2_PLAN.md`, and we saved it before any result of version 2.

**1. Test each factor alone.** Each month, we measured if stocks with a higher vote had a higher return in the next 21 trading days. Old stocks, 2014 to 2022 only. A t-value of about 2 is normal proof.

| Strength | Calm | Dip | Trend | Year high | Profit growth | Filing heartbeat | Share shrink | Steady | Serious filings |
|---|---|---|---|---|---|---|---|---|---|
| **+1.5** | **+1.3** | **+1.1** | **+0.9** | +0.4 | **+0.1** | 0.0 | -0.2 | -0.9 | -1.3 |

**Kept:** the five in bold. Year high is left out, because its votes are too similar to those of trend. **No factor reaches 2, so the evidence is weak.** Our filing heartbeat did not pass. Later we also tested **volume** (-0.3) and **market regime** (-2.1), with a plan that we wrote first ([ASSUMPTIONS.md](ASSUMPTIONS.md)). By our rule, neither of them would be chosen. [BACKTEST.md](BACKTEST.md) shows why we chose each factor, and if it helped on the new stocks.

**The five votes are not fully separate.** Trend and strength have a correlation of 0.55 on the old stocks, just below our limit of 0.6, and 0.57 on the new stocks. Trend voted for 97% of the buys. Profit growth had a score of only +0.1. The rule took it because it needed five.

**Where did the gain come from?** Mainly from the new rules, and not from the new factor. In 2023 to 2026, the factors of version 1 with the rules of version 2 had a better Sharpe than version 2 in two of three groups ([BACKTEST.md](BACKTEST.md)).

**2. Let the votes decide the sales.** In version 1, a moving stop made more than 90% of the sales. In version 2, the stop does not move and is far away, and the votes made 84% to 92% of the sales.

**3. Test on new stocks.** We drew 87 names by a fixed random number from the S&P 500 members of January 2014 (the list of 23 December 2013). The rules were frozen before the download (`SEAL_V2.json`).

**What we predicted, and what happened:** less profit than buy and hold (correct, 3 of 3 groups), a smaller worst drop than buy and hold (correct, 3 of 3), and a better Sharpe than version 1 (correct, 3 of 3).

**What we do not claim**

- **The votes are not proven.** Version 2 has a better Sharpe than only 24% to 46% of 500 runs with votes on random dates. In this test, each factor moves by a different time. If all five votes move together, which is fairer, version 2 beats 56%, 19% and 34%: the typical run was better in two of three groups. Proof needs 95%.
- **Other cut-offs are better in groups 2 and 3.** We do not switch to them, because we would choose with knowledge of the answer.
- **We have no proof that the smaller falls come from good timing.** If all five votes move together to other dates, version 2 has a smaller worst drop than 85%, 72% and 2% of the runs in groups 1, 2 and 3. Proof needs 95%. Buy and hold with the same share of the money in stocks had similar drops (11.0%, 10.3%, 20.7%), more profit, and a smaller worst month.
- In 2014 to 2022, version 2 beats version 1 in two of the three new groups, and on the old stocks version 1 was better.
- **This test is less blind than the first one.** The stop that does not move was a rejected design of version 1. We put it in version 2 after we saw that it made 13.0% per year in the sealed years, against 5.2%. The stocks of the final test were new, but the years were not.
- **Three groups are not three separate proofs.** They have the same years and the same market. The daily moves of buy and hold in the groups have a correlation of 0.57 to 0.85.
- 122 of the 470 possible names have no SEC id in the list that we used, and 11 drawn names had no full data. Many of those companies were bought or failed. Our groups contain only survivors, which helps all systems in the table. It can help our dip factor more, because a stock that survives has also recovered from its falls.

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
| 2014 to 2022 | 50% | 73% | 83% | 81% | 85% | 74% | 99% |
| 2023 to 2026 | 27% | 10% | 18% | 27% | 19% | 4% | 27% |

- **Nine cut-offs,** fixed before the first run. First period: 4.9% to 7.7% per year. Sealed period: 2.5% to 10.2%. None of them beats buy and hold.
- **Four designs.** After the first result we tried three corrections. All had a lower Sharpe, so we rejected them with a rule that we wrote before the runs. In the sealed period, one rejected design ("votes decide sales") made 13.0% per year. That is still below buy and hold, and we did not change the result of version 1 to it. But version 2 uses the same idea, so version 2 had knowledge of these years.
- **Cost.** In the sealed period: 6.2% per year with 0.05% cost, 5.2% with 0.1%, and 4.3% with 0.2%.

## Can you trust the tests?

- **What the seal covers.** The rules, the simulation and the list of names. It does not cover `data.py`, which downloads the prices. We cleaned that file after the freeze, and a repeat gave the same results for version 2.
- **The seal.** The rules and the predictions were frozen first (`SEAL.json`, `SEAL_V2.json`). If a frozen file changes, the program refuses to run the sealed test, and `tests/test_seal.py` fails.
- **`fivevotes/v2.py` is intentionally frozen** to preserve the integrity of the sealed backtest. The same is true for `settings.py`, `factors.py`, `backtest.py` and `experiments.py`. So we do not change their style either.
- **What you can and cannot check.** The first push to GitHub came after both sealed tests (created at 16:06 UTC). So the commit times of the two seals come only from our computer.
- **The time of the seal.** We published each seal on Vercel before the download: 15:09:07 UTC for version 1 (first sealed run at 15:10:26) and 15:42:34 UTC for version 2 (download from 15:42:39), on 27 December 2026. Those two pages need our login, so you cannot check the time yourself. We can show it in the live call.
- **No future data in the choice.** The score of a factor looks 22 trading days ahead, so `v2-factors` first cuts the data at the end of 2022. The last price in the choice is from 6 December 2022.
- **No future data.** A test cuts the data at random days, and the votes must stay the same. All 509 buys happened at the open of the trading day after the decision, and the report stops if one did not.
- **The log.** `runs.log` has the backtest runs that we used to build, choose and report the rules. It does not have the scores of single factors (`v2-factors` prints them), the shuffled runs, the runs that only draw the page, and repeats in a clean copy.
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
| `values.py` | the measured value behind each vote |
| `analysis.py` | costs, turnover, volatility, limits, and why a buy vote did not buy |
| `audit.py` | the known weak points in numbers |
| `extra.py` | volume and market regime, tested alone |
| `chart.py` | the chart in `BACKTEST.md` |
| `report.py` | runs all tests and writes `BACKTEST.md` and `BACKTEST.json` |
| `page.py` | writes the data of the demo page and `trades_v2.csv` |
| `__main__.py` | the commands |
| `web/` | the demo page: plain HTML, CSS and JavaScript, one file in `web/js` for each page |

The code folder is still called `fivevotes`, the first name of the project, so that the frozen code stays as it was. Check the style with `ruff check .` (the rules are in `pyproject.toml`).
