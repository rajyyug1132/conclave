# Assumptions log

Each line is a choice that we made without outside confirmation. The first part cannot change, because the rules are frozen.

| Choice | What we took | Why |
|---|---|---|
| Market and stocks | Large US stocks: 29 of the Dow 30 (January 2014) and 87 drawn from the S&P 500 (January 2014) | Easy to trade, long history, and a list from the past and not from today |
| Data | Yahoo Finance daily prices, adjusted for dividends and splits; SEC EDGAR reports | Free, and anyone can download them again |
| One bar | One trading day | We decide after the close and trade at the next open |
| Cost and slippage | 0.1% for each buy and each sell, together | Large US stocks have no or very small commission today, so this is mainly slippage. The report also shows 0.05%, 0.2% and 0.5% |
| Fill of a stop | At the stop price, or at the open if the price jumped past it, plus the cost | A stop does not protect against a jump in the night |
| Size | About 1% of the account at risk in each trade | A common rule for small accounts |
| Cash | Earns nothing | Simple, and it does not help our result |
| Factor levels | Round numbers, set before the first run: 2%, one third, one normal move, 0.9 and 1.3 times, 10% | Fitted levels would only describe the past |
| Weights | All votes are equal | The same reason |
| Taxes, and the effect of our own orders on the price | Not in the test | A small account in very large stocks |

## Volume and market regime: the plan, written before the test

Two common factors are not in our system: volume and market regime. We never tested them, so we do that now. **Version 2 is frozen, so the result cannot change it.** We use one definition for each, without a second try, on the 29 old stocks in 2014 to 2022 only.

- **Volume:** the volume of 20 days is at least 1.2 times that of 250 days. If the price rose in those 20 days, +1. If it fell, -1. All other cases are 0. The score is the same t-value as for the other ten factors.
- **Market regime:** the average of the 29 stocks is more than 2% above its 200-day average: +1. More than 2% below: -1. This vote is the same for all stocks on a day, so it cannot choose between stocks. We measure if the average return of the next 21 trading days follows the vote (correlation over time, as a t-value).
