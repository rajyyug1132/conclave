# Assumptions log

Each line is a choice that we made without outside confirmation. Version 3 is first, because it is the newest. The rules cannot change, because they are frozen.

## Version 3: the choices that the rules left open

An AI reviewer proposed the rules of version 3 ([V3_PLAN.md](V3_PLAN.md)), and Yyug accepted them. These details were not in those rules. The AI assistant chose them before the freeze, and Yyug can review them here.

| Choice | What we took | Why |
|---|---|---|
| Smallest buy | A buy of 1% of the account or less is skipped | The sector limit can leave a very small rest. A tiny position only costs money |
| A stock that does not fit | We skip it and go to the next stock in the buy list | The other way is to stop at the first one. Then one full sector would block all other buys |
| Sector value at a buy | The close price of the last day, and the buy value for stocks bought at the same open | We know these values before the open |
| Order of the two sales | First the limit for one stock, then the limit for the sector | One fixed order. Both sales happen at the next open |
| Half size | We calculate the normal size first (1% risk, at most 10%), then divide by 2. So the largest new position is 5% | The rule says "half size", and this is the simple reading |
| Highest value | The highest value at a close, and never less than the start value. It never resets | A loss from the first day also counts |
| First month | The loss counts from the start value | There is no month before |
| Stop on the day of the buy | It can act on the same day | The price can fall on that day too |
| Average daily range | 20 trading days, as in version 1 | We did not want a new number |
| Start of the filing count | 23 August 2004, when the SEC changed the item codes | The AI reviewer proposed this date, and Yyug accepted it. The normal rate of a company needs two years of reports, so the first heartbeat votes are in September 2006, before the test starts |
| The same company | The first four letters of the name in the SEC file of 2006, or two words, must be the same as in the member list | A ticker can belong to another company today. This found WM (Waste Management, not Washington Mutual), MNST and YUM |
| Fixed random number | 2007 | It is the first year of the test. We drew one time |
| Moved votes | All shifts of at least 60 trading days from both ends, the same shift in all groups: 1,642 runs | A very small shift is almost the real system |
| First page of the demo | Version 3 | It is the last frozen version, also if the rules of version 2 look better in the same years |
| Demo video | The same link now shows version 3. The video of version 2 stays at `demo-version-2.mp4` | The link is in the submission, and the site now starts with version 3 |
| Look of the demo | On 28 December at 12:13 IST we changed only the look of the page, and recorded the video again. No rule and no result changed | Each color has one meaning: green is the money, violet is the proof, and red is the crash or a sell |
| Later studies | We added three papers that are less positive for trend, strength and calm | A reader must see them next to the papers that support our factors |

**Three rules never acted in the test:** the sale of a part of a stock, the sale of a part of a sector, and the 20% limit. So the test does not show that they work. We tested them only on small made-up markets (`tests/test_v3.py`).

**The first push to GitHub came after both sealed tests of versions 1 and 2.** So the commit times of these two seals come only from our computer. Only the freeze of version 3 is public: GitHub received it before the download ([public activity](https://github.com/rajyyug1132/conclave/activity)).

## Versions 1 and 2

| Choice | What we took | Why |
|---|---|---|
| Market and stocks | Large US stocks: 29 of the Dow 30 (January 2014) and 87 drawn from the S&P 500 (January 2014) | Easy to trade, long history, and a list from the past. **But each stock must have prices until December 2026, so companies that failed or were bought are not in the test** |
| Data | Yahoo Finance daily prices, adjusted for dividends and splits; SEC EDGAR reports | Free, and anyone can download them again |
| One bar | One trading day | We decide after the close and trade at the next open |
| Cost and slippage | 0.1% for each buy and each sell, together | Large US stocks have no or very small commission today, so this is mainly slippage. The report also shows 0.05%, 0.2% and 0.5% |
| Fill of a stop | At the stop price, or at the open if the price jumped past it, plus the cost | A stop does not protect against a jump in the night |
| Size | About 1% of the account at risk in each trade, and at most 10% in one stock **on the day of the buy** | A common rule for small accounts |
| Cash | Earns nothing | Simple, and it does not help our result. Treasury bills paid about 4.5% per year in 2023 to 2026 |
| Factor levels | Round numbers, set before the first run: 2%, one third, one normal move, 0.9 and 1.3 times, 10% | Fitted levels would only describe the past |
| Weights | All votes are equal | The same reason |
| Equal totals | If more stocks have a buy vote than there are free places, the higher total goes first. If the totals are equal, the higher strength rank goes first. So strength has a little more influence than the other votes | We need one fixed order |
| Taxes, and the effect of our own orders on the price | Not in the test | A small account in very large stocks |

## Known weak points of the frozen rules

We found these after the freeze. We do not correct them, because a correction would be a new system. `python -m fivevotes audit` calculates the numbers.

| Weak point | What it means |
|---|---|
| The total loss limit starts again | After a sale of all stocks and 21 trading days, the system counts from the new, lower value. It can lose 20% again and again. In group 3 the worst drop (21.3%) came after the restart |
| The month limit does not sell | It only stops new buys. One month in group 3 ended at -6.4% |
| A position can grow | The 10% limit acts only at the buy. WDC grew to 32% of the account in group 3. WDC and STX, two companies of the same industry, together reached 52% on 18 June 2026 |
| Two trades made group 3 | WDC and STX made 92% of its profit. Without these two stocks: 1.7% per year, against 13.4% for buy and hold |
| Version 2 knew the years | Its fixed stop was a rejected design of version 1, and we had seen that design make 13.0% in the sealed years. The other limits also changed after we saw these years: 12 stocks (before 8), at most 10% in one stock (15%), month limit 5% (3%) and total limit 20% (15%) |
| The votes are related | Trend and strength have a correlation of 0.55 on the old stocks and 0.57 on the new stocks. Trend voted for 97% of the buys |
| The random test is not a perfect copy | It moves each factor by a different time, so fewer days reach +3, and the random runs have 42% to 50% of the money in stocks against our 55% to 64%. So we also moved all five factors together, to all 879 possible dates: version 2 beats 56%, 19% and 34% of these runs in Sharpe, and 85%, 72% and 2% in worst drop. The answer is the same: no proof |

**Smaller details of the simulation (`backtest.py`).** A second review found these. We checked each one in the data.

| Detail | What it means |
|---|---|
| The size of a trade does not count the cost | The fall to the stop is 1% of the account, and the cost comes on top. All 20 stops in 2023 to 2026 lost 1.01% to 1.04%. In 2014 to 2022, price jumps made the worst trade 1.68% |
| No waiting time after a stop | A stock can be bought again on the next day. This happened within 5 trading days after 6 of the 20 stops |
| The size uses two prices | The value of the account is from the last close. The number of shares uses the open price of the stock, because we buy at that price. In a real account, the order for the open needs a small estimate |
| Money from a sale is used at the same open | We sell first and buy then. A real account needs a broker that allows this |
| The total loss limit acts at the next open | A price jump in the night can make the loss larger than 20%, also before a restart |
| The month limit stays on until the end of the month | Also if the account recovers |
| A stop has no lower bound of 0 | The stop is 8 average daily ranges below the price. In all trades of the three groups, the lowest stop was at 17% of the price, so this never happened |
| Two profit numbers in SEC reports | "Net income" and "profit" with minority owners can differ. In 3 of 5,820 comparisons we compared one with the other, and no vote changed |

**The Sharpe with a real risk-free rate.** With Treasury bills (about 4.5%) as the risk-free rate, the distance to buy and hold is larger:

| Sharpe, 2023 to 2026 | Group 1 | Group 2 | Group 3 |
|---|---|---|---|
| Version 2, risk-free rate 0 (the reports) | 1.10 | 0.73 | 0.84 |
| Version 2, cash earns nothing | 0.56 | 0.20 | 0.56 |
| Version 2, cash earns the bill rate | 0.79 | 0.39 | 0.69 |
| Buy and hold | 0.91 | 0.73 | 0.89 |

**All three groups together.** One dollar, divided equally: version 2 made 9.4% per year with a worst drop of 8.8%. Buy and hold made 19.7% with 18.7%. The fund SPY, for the S&P 500, made 19.5% with 18.8%.

## Volume and market regime: the plan, written before the test

Two common factors are not in our system: volume and market regime. We had never tested them, so we do that here. **Version 2 is frozen, so the result cannot change it.** We use one definition for each, without a second try, on the 29 old stocks in 2014 to 2022 only.

- **Volume:** the volume of 20 days is at least 1.2 times that of 250 days. If the price rose in those 20 days, +1. If it fell, -1. All other cases are 0. The score is the same t-value as for the other ten factors.
- **Market regime:** the average of the 29 stocks is more than 2% above its 200-day average: +1. More than 2% below: -1. This vote is the same for all stocks on a day, so it cannot choose between stocks. We measure if the average return of the next 21 trading days follows the vote (correlation over time, as a t-value).

**The result** (`python -m fivevotes extra-factors`, first run after the plan was saved in git):

| Factor | Score (t-value) | Reading |
|---|---|---|
| Volume | -0.26 | No help. A move with high volume did not continue |
| Market regime | -2.05 | The opposite of what we expected. The next month was better after a weak market than after a strong one |

By the rule in `V2_PLAN.md`, a factor with a negative score is chosen only if there are no five others. There were five with a positive score, so neither of them would be in version 2. We do not turn the regime vote around to use its -2.05. That would be a new rule made from the answer, and with 12 factors tested, one score near 2 can come from luck.

## Other choices in the report

| Choice | What we took |
|---|---|
| Volatility | Standard deviation of the daily returns, times the square root of 252 |
| Sharpe | Mean daily return divided by its standard deviation, times the square root of 252. **The risk-free rate is 0** |
| "Winners" for buy and hold | The share of the stocks that rose from the first open to the last close. It is not the same thing as the share of trades that won, so compare it with care |
| Measured values | `values.py` measures them again, because the frozen code saves only the votes. The report stops if a value does not give the frozen vote |
| Why a buy vote did not buy | `analysis.py` finds the reason again from the trades and the limits. The report stops if one case has no reason |
