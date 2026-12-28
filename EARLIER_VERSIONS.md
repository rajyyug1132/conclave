# The earlier versions

Version 3 is our main result ([README.md](README.md)). This file keeps the details of versions 1 and 2, with all their bad results. All tables with the results are in [BACKTEST.md](BACKTEST.md).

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

## Risk limits of version 2

| Rule | Limit | Worst result: group 1, 2, 3 | What it did |
|---|---|---|---|
| Loss on one trade | 1% of the account | 1.02%, 1.03%, 1.04% | the stop acted 5, 9 and 6 times |
| Loss in one month, before a stop of new buys | 5% | 3.7%, 4.6%, 6.4% | stopped new buys 0, 3 and 4 times |
| Total drop, before a restart | 20% | 7.1%, 9.2%, 21.3% | sold all 0, 0 and 1 time, waited 21 trading days, and then started again with a new 20% |
| Size when we buy | 12 stocks, 10% in each | 12 stocks; the largest position grew to 11%, 17% and 32% | nothing: the limit acts only at the buy |

The system acts after a limit is reached, so a loss can go past it. **The total limit is not a floor.** In group 3 the drop was 20.9% at the close of 15 September 2026. The system sold all at the next open, waited, bought again, and then reached the worst drop of 21.3% on 20 November. After each restart, the system can lose 20% again. The month limit stops new buys, but it does not sell: one month in group 3 ended at -6.4%. The monthly limit counts from the end of the last month, so it can stop new buys in a month that ends with a smaller loss. No borrowing and no short selling. Each buy and each sell costs 0.1%, for commission and slippage together. [BACKTEST.md](BACKTEST.md) has each day when a limit or a stop acted.

## How we built version 2

The plan is in `V2_PLAN.md`, and we saved it before any result of version 2.

**1. Test each factor alone.** Each month, we measured if stocks with a higher vote had a higher return in the next 21 trading days. Old stocks, 2014 to 2022 only. A t-value of about 2 is normal proof. **No future data in the choice:** the score looks 22 trading days ahead, so `v2-factors` first cuts the data at the end of 2022. The last price in the choice is from 6 December 2022.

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
