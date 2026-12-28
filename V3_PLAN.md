# Version 3: the plan, written before any result of version 3 on its test years

**The idea.** Our own SEC filing factor comes back, and no stock or sector can take over the account. Then we test it one time on 2007 to 2013, with the crash of 2008, on stocks that we never used.

**Why.** In version 2, two stocks of one industry (WDC and STX) reached 52% of the account of group 3 and made 92% of its profit. The total loss limit started again after 21 days. And the gain of version 2 came mainly from its rules, not from its new factor.

**What we already know, so this is not a blank start**

- We know the results of versions 1 and 2 in 2014 to 2026. Version 3 is made from them.
- A reviewer (another AI session that Yyug asked) tried these exact rules on our three groups of new stocks in 2014 to 2026 first, and Yyug gave us the rules with those results. So 2014 to 2026 is not a test of version 3.
- The same reviewer counted which companies have full prices for 2005 to 2013, but calculated no result for these years.
- We and the AI know that 2008 was a crash, and roughly how markets moved until 2013. We do not know the result of these rules in these years.

## The rules

**Votes.** The five factors of version 1 with the levels of version 1: trend, strength, dip, calm, and filing heartbeat. Each votes +1, 0 or -1. The total is the sum. Votes use only data up to the close of day T. An SEC report counts from the day after its filing date.

**One day, in this order**

1. **Open: do what we decided after the last close.** First all sales, then the buys. Each buy and each sale costs 0.1% of its value.
2. **During the day: the stop.** If the lowest price of the day is at or below the stop, sell all shares at the stop price, or at the open price if it is lower. This can also happen on the day of the buy.
3. **Close: count the money.** The value of the account is the cash plus all shares at the close price. The highest value is the highest value of any close until now, and never less than the start value. It never resets.
4. **Limits.**
   - Month: compare with the value at the last close of the month before (for the first month, the start value). After a loss of 5% or more, there are no new buys until the end of the month.
   - Total, half size: if the account is 10% or more below its highest value, new buys at the next open are half size.
   - Total, stop: if the account is 20% or more below its highest value, sell all at the next open and stay out until the end of the test.
5. **Decide for the next open.**
   - Sell: each stock with a total of 0 or less.
   - Sell a part, stock: each other stock with more than 12% of the account goes back to 10%.
   - Sell a part, sector: then add the shares of the account in each sector, without the stocks that we sell, and with the smaller parts of the line before. A sector with more than 30% goes back to 25%: all its stocks become smaller by the same factor.
   - The number of shares to sell is fixed at this moment, with the close price.
   - Buy list: all stocks with a total of +3 or more that we do not hold at this close, in the order of the total. If totals are equal, the higher strength rank goes first.

**The buys at the open.** Go through the buy list in order. Stop when we hold 12 stocks. For each stock:

- The stop is 8 average daily ranges (20 days, known at the last close) below the open price, and never below 0. It does not move.
- The size: if the price falls from the open to the stop, the loss with both costs is 1% of the account. At most 10% of the account. Half of this size if the half-size limit is on.
- Then not more than the free room in the sector: 25% of the account minus the value of the stocks of this sector that we hold now. We use the close price of the last day, and the buy value for stocks bought at this open.
- Then not more than the cash, with the cost of the buy.
- If the result is 1% of the account or less, skip this stock and go to the next one.
- "The account" is always the value at the last close.

**Sector:** the first two digits of the SEC industry code (SIC).

**End of the test:** sell all at the last close.

## Check on the years that we already know

We ran version 3 on the three groups of version 2 (`python -m fivevotes v3-check`). The reviewer had given us these values for the same rules. The largest difference is 0.13 points, so we continue. Our limit was 0.5 points.

| Profit per year | Group 1 | Group 2 | Group 3 |
|---|---|---|---|
| 2023 to 2026, reviewer | 12.7% | 3.8% | 8.7% |
| 2023 to 2026, our code | 12.7% | 3.7% | 8.7% |
| 2014 to 2022, reviewer | 3.3% | 2.1% | 4.3% |
| 2014 to 2022, our code | 3.3% | 2.2% | 4.3% |

These years are not a test. On them, version 3 is almost the same as the old factors with the rules of version 2. No stock or sector became too large often: there were only two partial sales in all six runs.

A second simulator (`tests/second_simulator.py`) is written only from the text of this plan. It gives the same account value on each day.

## The test: 2007 to 2013

- **Stocks.** The members of the S&P 500 on 27 December 2006 (github.com/fja05680/sp500), without our 116 stocks of versions 1 and 2. The list with the SEC ids is in `universe_v3.json`: 225 possible names. We draw them in a fixed random order (seed 2007) and take the first 87 that pass, in three groups of 29.
- **A name passes if** it has all four prices, above zero, on each trading day of the fund SPY from 3 January 2005 to 31 December 2013; an 8-K report between 23 August 2004 and 31 December 2006 under the same SEC id; an industry code; and the same company name in the SEC file at the end of 2006 as in the member list (the first four letters, or two words). The last rule finds tickers that belong to another company today. Each skipped name is saved with its reason. If fewer than 87 names pass, the three groups become smaller and stay equal.
- **Data.** Prices from 3 January 2005 (Yahoo). 8-K reports from 23 August 2004, because the SEC changed the item codes on that day.
- **Period.** 3 January 2007 to 31 December 2013, one time.
- **We compare with** buy and hold of the same stocks, buy and hold with the same share of the money in stocks, and the same five factors with the rules of version 2.

**The main luck test.** We move all five votes of all stocks together, by the same number of days in all three groups, to all possible dates (at least 60 days away). The account for this test has equal money in the three groups. We count the share of these runs that version 3 beats in Sharpe. We also report each group, the worst drop and the profit.

**The pass lines**

- **Risk passes** if the worst drop of version 3 is below 20% in all three groups.
- **Edge passes** if version 3 beats at least 95% of the runs of the main luck test. If not, we have no proof of an edge.

**Our predictions**

1. Version 3 makes less profit per year than buy and hold in at least two of three groups.
2. Risk passes.
3. The worst drop is less than half of the worst drop of buy and hold in all three groups.
4. Edge does not pass.
5. The Sharpe of version 3 is close to that of the same factors with the rules of version 2: less than 0.15 apart in each group.

**What makes this test weaker than it looks**

- Only companies that still exist with the same ticker are in the test. Companies that failed or were bought in or after 2008 are missing. So 2008 looks better than it was, for version 3 and for buy and hold.
- The industry codes are from today and not from 2007.
- We know that 2008 was a crash. Rules with a trend factor and loss limits usually look good in a crash, and the person who chose these years knew that too.
- Prices are adjusted for dividends and splits with the data of today.

**After the result, we change no rule.** If version 3 fails, we report the failure first.
