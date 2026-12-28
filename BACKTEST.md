# Backtest report

Made by `python -m fivevotes report`. All results are after costs. No real money.

We made three versions. Version 3 is the last one, and its test is the main result. Versions 1 and 2 are below, with all their bad results.

## Main result: version 3, tested one time on 2007 to 2013

**Edge did not pass.** Version 3 has a better Sharpe than 86% of the runs with moved votes. Proof needs 95%. So we have no proof that the votes can predict prices.

**Risk passed.** The worst drop was below 20% in all three groups, also in the crash of 2008.

| Group |  | Profit per year | Volatility | Worst drop | Worst month | Fall in the crash** | Sharpe | In stocks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Version 3** | 4.5% | 8.2% | 15.2% | 6.8% | 13.1% | 0.58 | 40% |
| 1 | Same factors, rules of version 2 | 7.2% | 9.9% | 17.2% | 6.9% | 14.7% | 0.75 | 49% |
| 1 | Buy and hold | 7.8% | 26.0% | 65.0% | 23.6% | 64.6% | 0.42 | 100% |
| 1 | Same money* | 3.9% | 10.4% | 32.3% | 9.6% | 32.0% | 0.42 | 40% |
| 2 | **Version 3** | 2.9% | 7.2% | 16.3% | 7.0% | 10.4% | 0.44 | 40% |
| 2 | Same factors, rules of version 2 | 4.5% | 9.3% | 20.3% | 7.0% | 13.7% | 0.52 | 54% |
| 2 | Buy and hold | 9.5% | 23.3% | 52.0% | 21.1% | 50.7% | 0.51 | 100% |
| 2 | Same money* | 4.3% | 9.2% | 23.9% | 8.3% | 22.6% | 0.51 | 40% |
| 3 | **Version 3** | 4.7% | 8.7% | 14.9% | 6.4% | 9.6% | 0.57 | 47% |
| 3 | Same factors, rules of version 2 | 6.5% | 9.9% | 17.4% | 5.3% | 10.1% | 0.68 | 56% |
| 3 | Buy and hold | 7.9% | 22.3% | 52.0% | 15.9% | 50.2% | 0.45 | 100% |
| 3 | Same money* | 4.3% | 10.6% | 27.7% | 7.3% | 26.6% | 0.45 | 47% |
| All | **Version 3** | 4.1% | 7.6% | 15.1% | 6.6% | 11.1% | 0.57 |  |
| All | Same factors, rules of version 2 | 6.1% | 9.2% | 17.7% | 6.3% | 12.9% | 0.69 |  |
| All | Buy and hold | 8.4% | 23.4% | 55.6% | 20.2% | 55.2% | 0.46 |  |
| All | Same money* | 4.2% | 9.9% | 27.2% | 8.4% | 27.0% | 0.47 |  |

*Buy and hold with the same share of the money in stocks as version 3. **From the highest close of the S&P 500 index on 9 October 2007 to its lowest close on 9 March 2009.

![The value of one dollar in each group, 2007 to 2013](docs/growth_v3.svg)

**What we got, and what it cost.** With equal money in the three groups, version 3 fell 15% at worst, and buy and hold fell 56%. But it made 4.1% per year, and buy and hold made 8.4%.

**It missed the recovery.** In 2009, buy and hold made 20% to 43%, and version 3 made 2% to 4%. It held about 8 stocks on each day of 2009, but a new position was only 2% of the account (7% in 2007). Prices moved a lot, so a fixed risk of 1% gave small positions, and half size made them smaller still. Only 14% of the money was in stocks.

**The new limits of version 3 did not make a better system.** The same five factors with the rules of version 2 made more profit (6.1% per year) and had a better Sharpe (0.69 against 0.57) in all three groups. The new limits made the worst drop smaller. Without them, it was above 20% in group 2.

**Read this test with care.**

- **Only companies that still exist are in the test.** Banks such as Lehman Brothers and Washington Mutual are missing. So 2008 looks better than it was, for all rows.
- All 867 buys happened at the open of the trading day after the decision. The report stops if one did not.
- We and the AI know that 2008 was a crash. A trend factor and loss limits usually look good in a crash.
- The three groups have the same years, so they are not three separate proofs. The industry codes are from today. The Sharpe uses a risk-free rate of 0, and cash earns nothing.
- The rules of version 2 look better here. We do not go back to them, because we would choose with knowledge of the answer.

## Version 3: what we predicted, and what happened

We wrote the predictions and the pass lines in [V3_PLAN.md](V3_PLAN.md) before the download. The rules were frozen at 04:58:53 UTC on 28 December 2026, GitHub received the seal at 04:58:54 UTC, and the test started at 05:02:15 UTC, after the download. Anyone can check the time of the push in the [public activity of the repository](https://github.com/rajyyug1132/conclave/activity).

| Prediction | Result |  |
| --- | --- | --- |
| Less profit per year than buy and hold in at least 2 groups | 3 of 3 | correct |
| Risk passes: worst drop below 20% in all groups | 15.2%, 16.3%, 14.9% | correct |
| Worst drop less than half of that of buy and hold in all groups | 3 of 3 | correct |
| Edge does not pass: below 95% | 86% | correct |
| Sharpe less than 0.15 away from the same factors with the rules of version 2, in all groups | 0.17, 0.08, 0.11 | **wrong** |

## Version 3: results against our targets and limits

| Target or limit | Group 1 | Group 2 | Group 3 |
| --- | --- | --- | --- |
| Profit in one month: 1% | average 0.37%, **missed**; reached in 39% of months | average 0.24%, **missed**; reached in 29% of months | average 0.39%, **missed**; reached in 39% of months |
| Loss on one trade: 1% of the account, with costs | 1.09%, **missed**; the stop acted 26 times | 1.00%, met; the stop acted 18 times | 1.05%, **missed**; the stop acted 14 times |
| One stock: 10% at a buy, back to 10% above 12% | largest 10.7% | largest 11.2% | largest 11.1% |
| One sector: 25% at a buy, back to 25% above 30% | largest 25.2% | largest 25.4% | largest 25.5% |
| Loss in one month: no new buys after 5% | worst 6.8%; acted 4 times | worst 7.0%; acted 2 times | worst 6.4%; acted 3 times |
| Half size: from 10% below the highest value | started 13 times | started 16 times | started 16 times |
| Total drop: sell all at 20% and stay out | 15.2%, met | 16.3%, met | 14.9%, met |

The loss at a stop includes both costs, so a normal stop loses exactly 1.00%. A trade can lose a little more if the price jumps past the stop.

## Version 3: did each limit help?

We switch off one limit and keep the others. Each cell shows the profit per year, the worst drop and the Sharpe. We calculated this after the test, and we change no rule.

|  | Group 1 | Group 2 | Group 3 |
| --- | --- | --- | --- |
| **Version 3, all limits on** | 4.5%, 15.2% (0.58) | 2.9%, 16.3% (0.44) | 4.7%, 14.9% (0.57) |
| Off: Half size after a 10% loss | 7.3%, 17.0% (0.77) | -1.6%, 20.2% (-0.34) | 6.8%, 16.4% (0.72) |
| Off: At most 25% in one sector at a buy, back to 25% above 30% | 4.4%, 15.2% (0.57) | 2.9%, 16.3% (0.44) | 4.9%, 15.7% (0.59) |
| Off: One stock back to 10% above 12% | 4.5%, 15.2% (0.58) | 2.9%, 16.3% (0.44) | 4.7%, 14.9% (0.57) |
| Off: No new buys after a 5% loss in a month | 4.5%, 15.2% (0.58) | 3.0%, 16.3% (0.44) | 4.7%, 15.1% (0.57) |
| Off: Sell all and stay out after a 20% loss | 4.5%, 15.2% (0.58) | 2.9%, 16.3% (0.44) | 4.7%, 14.9% (0.57) |

- **Half size mattered most, in both directions.** In groups 1 and 3 it cost 2% to 3% of profit per year, mainly in 2009, 2010 and 2012 (see the table for each year). In group 2 it saved the system: without it, the account fell 20% in 2009, sold all and stayed out.
- **Two limits never acted.** No stock grew above 12% and no account fell 20%. So this test says nothing about these two rules.
- **The sector limit** acted only at buys, and changed little.

## Version 3: why each factor, and did it help?

**Alone:** did stocks with a higher vote have a better next month? The number is a t-value, and about 2 is normal proof. **Helped:** the Sharpe of version 3, minus its Sharpe if this factor always votes 0. Groups 1, 2 and 3.

| Factor | Why we chose it | What one source found | Alone | Helped |
| --- | --- | --- | --- | --- |
| **Trend** | Stay out of long falls. | Rules with a moving average on the Dow Jones index, 1897 to 1986: after a buy signal, returns were higher and calmer than after a sell signal ([Brock, Lakonishok and LeBaron, 1992](https://econpapers.repec.org/RePEc:bla:jfinan:v:47:y:1992:i:5:p:1731-64)). | -0.8, -0.2, -0.4 | -0.03, +0.03, +0.22 |
| **Strength** | Stocks that rose more than others often continue for some months. | Buying the past winners and selling the past losers made a profit over the next 3 to 12 months ([Jegadeesh and Titman, 1993](https://econpapers.repec.org/RePEc:bla:jfinan:v:48:y:1993:i:1:p:65-91)). | -1.5, -2.0, -1.7 | -0.38, -0.25, -0.11 |
| **Dip** | After a large fall in one week, a price often recovers a part of it. | The winners and losers of one week often turned around in the next week ([Lehmann, 1990](https://www.nber.org/papers/w2533)). | +0.4, -0.8, +0.8 | +0.11, -0.30, -0.06 |
| **Calm** | Take less risk when prices move more than normal. | Portfolios that take less risk when prices move a lot had a better Sharpe ([Moreira and Muir, 2017](https://www.nber.org/papers/w22208)). | +1.4, -0.7, -0.7 | +0.10, -0.05, +0.30 |
| **Heartbeat** | Many unplanned reports can be a warning. | Companies that file 8-K reports more often had lower returns later ([Zhao, 2017](https://econpapers.repec.org/RePEc:inm:ormnsc:v:63:y:2017:i:5:p:1382-1404)). | -0.8, +1.2, +0.6 | +0.08, -0.10, +0.08 |

**Helped in all three groups: none. No factor has proof here.** Strength made the result worse in all three groups. Stocks with a high strength vote had a worse next month than the others in each year from 2008 to 2011, in all three groups. So the factor with the most famous source was our worst one in this test.

**Later studies are less positive for three of these factors.**

- *Trend:* the best simple rule on the Dow Jones index did not repeat its result in the next ten years ([Sullivan, Timmermann and White, 1998](https://www.fmg.ac.uk/sites/default/files/2020-11/dp303.pdf)).
- *Strength:* it can lose a lot after a market fall, when prices move a lot and the market recovers ([Daniel and Moskowitz, 2016](https://www.nber.org/papers/w20439)). Our test years look the same: the score was negative from 2008 to 2011.
- *Calm:* less risk when prices move a lot did not give a better result in general ([Cederburg, O'Doherty, Wang and Yan, 2020](https://www.lehigh.edu/~xuy219/research/COWY.pdf)).

**About the sources.** We looked for them on 28 December, after we chose the factors. So they explain the ideas, but they were not the reason for our choice. We read the summary of each paper, and not the full paper. Their rules are not the same as ours.

**Where our own factor came from.** The AI assistant proposed the filing heartbeat in its first plan on 27 December 2026, and named no source. On the same evening, it had read notes about StockRAG, an earlier project of Yyug that works with SEC reports. That is probably the origin, but we cannot prove it. **The idea is not new:** one day later, we found that Zhao had published a close idea in 2017. That paper compares companies by how often they file. Our factor compares a company with its own normal rate, and it leaves out planned reports.

## Version 3: is it luck?

We moved all five votes of all stocks together, to all 1642 possible dates. The table shows the share of these runs that version 3 beats. The main number is the Sharpe of all groups together. Proof needs 95%.

| Version 3 has | Group 1 | Group 2 | Group 3 | **All together** |
| --- | --- | --- | --- | --- |
| Better Sharpe | 90% | 59% | 82% | 86% |
| Smaller worst drop | 93% | 79% | 85% | 85% |
| More profit | 89% | 58% | 84% | 86% |

**Answer: we have no proof of an edge.** The number is below the line that we set before the test.

## Version 3: each year

| Group |  | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Version 3** | 11.5% | -13.6% | 4.3% | 5.9% | -5.3% | 7.1% | 26.2% |
| 1 | Version 3 without half size | 11.5% | -14.8% | 8.6% | 10.1% | -3.9% | 16.7% | 28.3% |
| 1 | Buy and hold | 6.2% | -45.5% | 42.5% | 17.3% | 1.2% | 27.7% | 34.9% |
| 2 | **Version 3** | 3.9% | -7.9% | 1.6% | 6.9% | -5.1% | -0.3% | 24.3% |
| 2 | Version 3 without half size | 3.9% | -11.0% | -3.5% | 0.0% | 0.0% | 0.0% | 0.0% |
| 2 | Buy and hold | 10.8% | -37.4% | 29.3% | 23.2% | 6.2% | 12.2% | 43.2% |
| 3 | **Version 3** | 2.2% | -8.5% | 3.9% | 10.6% | -1.7% | 5.0% | 24.4% |
| 3 | Version 3 without half size | 2.2% | -8.5% | 8.2% | 15.3% | -2.1% | 9.4% | 26.4% |
| 3 | Buy and hold | -4.5% | -25.9% | 20.4% | 18.8% | 10.0% | 14.8% | 32.9% |

**What version 3 held,** as an average of the three groups:

|  | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Stocks held at a close | 8.8 | 4.3 | 8.1 | 10.8 | 7.9 | 11.6 | 11.6 |
| Size of a new position | 6.7% | 3.8% | 1.8% | 4.1% | 5.4% | 4.5% | 6.9% |
| Money in stocks | 59% | 19% | 14% | 39% | 42% | 48% | 74% |

Group 1: 288 trades, 56% with a profit, 81 days on average; group 2: 296 trades, 53% with a profit, 78 days on average; group 3: 283 trades, 53% with a profit, 80 days on average.

## Version 3 on the years that we already knew

This is not a test. We made version 3 with knowledge of these years.

| Years | Group | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- | --- |
| 2023 to 2026 | 1 | 12.7% | 8.8% | 1.47 |
| 2023 to 2026 | 2 | 3.7% | 9.3% | 0.44 |
| 2023 to 2026 | 3 | 8.7% | 9.3% | 1.04 |
| 2014 to 2022 | 1 | 3.3% | 13.4% | 0.40 |
| 2014 to 2022 | 2 | 2.2% | 15.8% | 0.29 |
| 2014 to 2022 | 3 | 4.3% | 13.7% | 0.48 |

## Version 3: other costs

Cost and slippage for each buy and each sell. In a crash, the real cost can be higher than 0.1%. Profit per year, and the Sharpe.

| Cost on each side | Group 1 | Group 2 | Group 3 |
| --- | --- | --- | --- |
| 0.05% | 4.8% (0.61) | 3.1% (0.45) | 4.9% (0.59) |
| 0.10% (our rule) | 4.5% (0.58) | 2.9% (0.44) | 4.7% (0.57) |
| 0.20% | 4.0% (0.53) | 2.5% (0.39) | 4.1% (0.52) |
| 0.50% | 2.5% (0.38) | 0.6% (0.12) | 2.4% (0.34) |

## Version 3: buy votes that did not buy

One stock on one day is one case. The system does not save the reason, so the report finds it again from the trades and the limits, and it stops if one case has no reason.

| Reason | Group 1 | Group 2 | Group 3 |
| --- | --- | --- | --- |
| The loss limit of the month stopped all new buys. | 63 | 52 | 24 |
| The system was out of the market after the total loss limit. | 0 | 0 | 0 |
| All 12 places were in use, or went to stocks with more votes. | 2423 | 2397 | 2085 |
| The sector already had almost 25% of the account. | 0 | 0 | 28 |
| The price moves so much that the position was too small: at most 1% of the account. | 19 | 17 | 42 |
| The test ended on this day. | 9 | 10 | 7 |

## Version 3: when the limits acted

**Group 1**

- No new buys until the end of the month, from: 2008-01-18, 2011-06-15, 2011-08-05, 2012-05-17
- Half size: 2008-06-26 to 2009-12-23, 2009-12-29 to 2010-01-04, 2010-01-22 to 2010-03-05, 2010-05-07 to 2010-05-10, 2010-05-20 to 2010-05-27, 2010-06-01 to 2010-06-02, 2010-06-04 to 2010-06-16, 2010-06-22 to 2010-09-16, 2011-08-04 to 2012-02-28, 2012-03-05 to 2012-03-08, 2012-05-09 to 2012-07-19, 2012-07-24 to 2012-07-26, 2012-11-14 to 2012-11-16
- Stops, with the loss of the account: EFX 2007-03-05 (-0.31%), MCO 2007-03-13 (-1.00%), NI 2007-05-30 (-0.99%), NBR 2007-08-06 (-1.00%), WHR 2007-08-09 (-1.00%), TXT 2007-08-10 (-1.00%), BMY 2007-08-16 (-1.00%), TXT 2008-01-22 (-1.09%), PFG 2008-01-23 (-1.00%), TEX 2008-06-26 (-1.00%), OMC 2008-07-07 (-1.03%), NBR 2008-08-04 (-0.50%), AAPL 2008-09-18 (-0.50%), SNA 2008-10-10 (-1.00%), MCO 2010-05-10 (-1.00%), NOC 2010-05-21 (-1.03%), NVDA 2011-07-14 (-1.00%), SNA 2011-08-03 (-1.00%), NBR 2011-08-05 (-1.00%), EMN 2011-08-08 (-1.00%), IP 2011-08-09 (-1.00%), CL 2011-08-09 (-0.95%), MS 2012-05-16 (-1.00%), ADSK 2012-05-18 (-1.00%), EFX 2013-02-26 (-1.00%), GIS 2013-09-30 (-0.90%)
- Sell all: never. Sell a part of a stock or a sector: never.

**Group 2**

- No new buys until the end of the month, from: 2011-06-10, 2011-08-08
- Half size: 2008-01-22 to 2008-01-24, 2008-01-25 to 2008-02-01, 2008-02-04 to 2008-05-15, 2008-05-21 to 2008-05-22, 2008-05-23 to 2008-05-29, 2008-06-02 to 2008-06-04, 2008-06-06 to 2010-04-06, 2010-04-07 to 2010-04-08, 2010-05-06 to 2010-05-10, 2010-05-14 to 2010-09-08, 2011-08-04 to 2012-03-26, 2012-03-28 to 2012-04-02, 2012-04-04 to 2012-04-17, 2012-04-18 to 2012-04-26, 2012-05-03 to 2012-09-06, 2012-10-24 to 2013-01-18
- Stops, with the loss of the account: GT 2007-07-26 (-1.00%), SSP 2008-07-01 (-0.50%), DOV 2008-09-18 (-1.00%), HAS 2008-10-10 (-0.50%), LNC 2011-06-10 (-1.00%), ECL 2011-07-29 (-1.00%), TSN 2011-08-04 (-1.00%), QCOM 2011-08-08 (-1.00%), GT 2011-08-08 (-1.00%), ADP 2011-08-08 (-1.00%), BIIB 2011-08-09 (-1.00%), LNC 2012-06-04 (-1.00%), ADM 2012-07-16 (-0.50%), VRSN 2012-10-26 (-0.71%), MBI 2012-11-13 (-1.00%), SSP 2013-02-26 (-0.51%), TGT 2013-08-22 (-0.88%), SSP 2013-11-08 (-1.00%)
- Sell all: never. Sell a part of a stock or a sector: never.

**Group 3**

- No new buys until the end of the month, from: 2010-05-20, 2011-08-04, 2012-05-18
- Half size: 2008-09-17 to 2008-09-18, 2008-09-22 to 2009-12-14, 2009-12-17 to 2009-12-21, 2009-12-23 to 2009-12-24, 2009-12-31 to 2010-01-04, 2010-01-22 to 2010-01-27, 2010-01-28 to 2010-02-01, 2010-02-04 to 2010-02-16, 2010-07-06 to 2010-07-07, 2011-08-08 to 2011-11-07, 2011-11-21 to 2011-11-30, 2011-12-06 to 2011-12-07, 2011-12-08 to 2011-12-20, 2012-01-05 to 2012-01-10, 2012-01-27 to 2012-02-01, 2012-05-14 to 2012-08-03
- Stops, with the loss of the account: SWK 2007-08-01 (-1.00%), AZO 2007-08-03 (-1.00%), KR 2007-08-08 (-1.00%), LMT 2008-10-10 (-1.00%), CNP 2010-05-06 (-1.00%), DRI 2010-05-25 (-1.00%), LMT 2011-08-04 (-1.00%), DTE 2011-08-08 (-0.96%), VNO 2011-08-08 (-1.00%), AZO 2011-08-08 (-1.00%), BEN 2011-08-08 (-1.00%), SWK 2012-05-17 (-1.00%), AEP 2013-06-03 (-0.95%), SWK 2013-10-16 (-1.05%)
- Sell all: never. Sell a part of a stock or a sector: never.

## Version 3: which stocks are in the test, and which are missing

The S&P 500 had 500 members on 2006-12-27. We could not find an SEC id of today for 188 of them: most of these companies were bought, failed or changed their ticker. 87 were in our older groups. From the other 225 names, we drew 115 until 87 passed.

- **Group 1:** NI, HBAN, AAPL, PEG, CL, AVY, BSX, NBR, NVDA, WHR, NOC, PNC, EFX, MAS, MS, TXT, EMN, BMY, IP, SNA, MCO, ADSK, GIS, EBAY, SCHW, PFG, TEX, KLAC, OMC
- **Group 2:** PAYX, DHI, LNC, DOV, TSN, PGR, QCOM, TGT, NEM, EXC, SYK, MBI, ADM, D, CVS, SSP, ADP, RF, VRSN, HAL, ECL, HON, BIIB, ITW, HAS, GT, KMB, MO, NOV
- **Group 3:** DTE, ATI, GD, SO, PHM, KR, AZO, DUK, SWK, CTAS, EOG, VNO, HUM, ROK, PPG, FHN, RHI, STZ, UPS, CNP, LMT, AEP, ALL, ZION, DRI, XEL, BEN, BAX, SANM

These 28 drawn names did not pass:

| Name | Reason |
| --- | --- |
| BUD | no prices on 1131 of 2265 days |
| MNST | another company: HANSEN NATURAL CORP and not Monster Worldwide |
| WM | another company: WASTE MANAGEMENT INC and not Washington Mutual |
| SLE | no data for this ticker (HTTP 400) |
| PDCO | no data for this ticker (HTTP 404) |
| SUN | no prices on 1944 of 2265 days |
| MI | no data for this ticker (HTTP 400) |
| STI | no data for this ticker (HTTP 400) |
| XRX | no 8-K report before 2007 under this SEC id |
| CMA | no data for this ticker (HTTP 400) |
| EQR | no data for this ticker (HTTP 400) |
| CCU | no 8-K report before 2007 under this SEC id |
| SNDK | no data for this ticker (HTTP 400) |
| CI | no 8-K report before 2007 under this SEC id |
| MDT | no 8-K report before 2007 under this SEC id |
| DELL | no data for this ticker (HTTP 400) |
| PX | no data for this ticker (HTTP 404) |
| JNPR | no data for this ticker (HTTP 404) |
| YUM | another company: YUM BRANDS INC and not Tricon Global Restaurants |
| CC | no data for this ticker (HTTP 400) |
| PD | no data for this ticker (HTTP 400) |
| ASH | no 8-K report before 2007 under this SEC id |
| SNV | no data for this ticker (HTTP 400) |
| HES | no data for this ticker (HTTP 404) |
| ADCT | no data for this ticker (HTTP 400) |
| DOW | no data for this ticker (HTTP 400) |
| IGT | no data for this ticker (HTTP 404) |
| BK | no data for this ticker (HTTP 400) |

# Version 2: 87 new stocks, 2023 to 2026

| Group |  | Profit per year | Volatility | Worst drop | Worst month | Sharpe | Winners** | In stocks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Version 2** | 9.1% | 8.2% | 7.1% | 3.7% | 1.10 | 54% | 57% |
| 1 | Buy and hold | 18.1% | 14.8% | 18.6% | 6.0% | 1.22 | 83% | 100% |
| 1 | Same money* | 10.3% | 8.5% | 11.0% | 3.5% | 1.22 | 83% | 57% |
| 1 | Version 1 | 6.8% | 13.0% | 11.6% | 7.0% | 0.57 | 40% | 81% |
| 2 | **Version 2** | 6.0% | 8.4% | 9.2% | 4.6% | 0.73 | 50% | 64% |
| 2 | Buy and hold | 14.4% | 13.9% | 15.8% | 5.7% | 1.05 | 83% | 100% |
| 2 | Same money* | 9.2% | 8.9% | 10.3% | 3.7% | 1.05 | 83% | 64% |
| 2 | Version 1 | -0.4% | 12.3% | 16.5% | 6.7% | 0.03 | 39% | 80% |
| 3 | **Version 2** | 12.8% | 15.8% | 21.3% | 6.4% | 0.84 | 46% | 55% |
| 3 | Buy and hold | 25.7% | 24.2% | 35.2% | 8.8% | 1.08 | 72% | 100% |
| 3 | Same money* | 14.3% | 13.4% | 20.7% | 4.9% | 1.08 | 72% | 55% |
| 3 | Version 1 | 1.6% | 13.4% | 16.3% | 7.5% | 0.19 | 36% | 73% |

*Buy and hold with the same share of the money in stocks as version 2. The rest is cash. We set this share again each day, without cost, so it has the same Sharpe as buy and hold. **For version 2, the trades that made a profit. For buy and hold, the stocks that rose.

![The value of one dollar in each group](docs/growth.svg)

**What we gave up, and what we got.** Version 2 made less profit than buy and hold. Its volatility, worst drop and worst month were smaller, in all three groups. The main reason is the size of the positions. One trade can lose about 1% of the account, and the stop is far away, so each position is small. Only 55% to 64% of the money was in stocks. The cash missed a strong market, and it also missed the falls.

**What this does not mean.** Version 2 has a better Sharpe than buy and hold in 0 of 3 groups, so it did not pay better for the risk that it took. Buy and hold with the same money in stocks had a smaller worst month in all three groups. So the smaller falls come mainly from small positions. We have no proof of good timing: if we move all votes together to other dates, version 2 has a smaller worst drop than 85%, 72% and 2% of the runs. Proof needs 95%.

**All three groups together,** with equal money in each: version 2 made 9.4% per year with a worst drop of 8.8% and a Sharpe of 1.05. Buy and hold made 19.7% with 18.7% and 1.20.

**Read the numbers with care.** The Sharpe uses a risk-free rate of 0, and cash earns nothing. All stocks still existed in December 2026, so failed companies are missing. In group 3, two trades (WDC and STX) made 92% of the profit. The three groups have the same years, so they are not three separate proofs. [ASSUMPTIONS.md](ASSUMPTIONS.md) has all known weak points.

## Results against our targets and limits

| Target or limit | Group 1 | Group 2 | Group 3 |
| --- | --- | --- | --- |
| Profit in one month: 1% | average 0.73%, **missed**; reached in 52% of months | average 0.49%, **missed**; reached in 50% of months | average 1.01%, met; reached in 50% of months |
| Loss on one trade: 1% of the account | 1.02%, **missed** | 1.03%, **missed** | 1.04%, **missed** |
| Loss in one month: no new buys after 5% | 3.7%; the rule acted 0 times | 4.6%; the rule acted 3 times | 6.4%; the rule acted 4 times |
| Total drop: sell all at 20% | 7.1%, met | 9.2%, met | 21.3%, **missed** |

We set the size of a trade so that the fall to the stop costs 1% of the account. The cost of the buy and the sale comes on top. So each of the 20 stops lost a little more than 1%.

## Did each factor help?

**Alone:** did stocks with a higher vote have a better next month? The number is a t-value, and about 2 is normal proof. **Helped:** the Sharpe of version 2, minus its Sharpe if this factor always votes 0. A positive number means that the factor helped. Old stocks are 2014 to 2022, and the groups are 2023 to 2026.

| Factor | Why we chose it | Alone, old stocks | Alone, groups 1, 2, 3 | Helped, old stocks | Helped, groups 1, 2, 3 |
| --- | --- | --- | --- | --- | --- |
| **Strength** | Stocks that rose more than others often continue for some months. | +1.5 | +1.1, -2.0, +0.3 | -0.02 | -0.07, -0.41, +0.00 |
| **Calm** | Stocks with small moves often gave a better return for their risk. | +1.3 | +1.0, -2.7, -1.1 | +0.09 | +0.26, +0.06, +0.02 |
| **Dip** | After a large fall in one week, a price often recovers a part of it. | +1.1 | +0.9, +3.3, +1.1 | +0.03 | +0.19, +0.02, +0.03 |
| **Trend** | Long falls often happen below the long average, so stay out there. | +0.9 | -0.3, -1.3, -0.3 | -0.00 | +0.12, -0.27, +0.03 |
| **Profit growth** | Prices often need time to follow good or bad profit news. | +0.1 | +0.6, +0.1, +1.1 | +0.06 | +0.14, +0.23, +0.39 |

**Helped in all three groups:** calm, dip, profit growth. This is only a rough sign. If one factor votes 0, fewer stocks reach +3, so the system also buys less.

We chose the factors only with the scores on the old stocks. We calculated the other columns after the test, and we change no rule with them.

## Where did the gain come from?

Version 2 changed two things: one factor (profit growth in place of the filing heartbeat) and the rules (a stop that does not move, a sale at 0, smaller positions, other limits). The table shows the profit per year, with the Sharpe.

| Years | Group | Version 1 | Factors of version 1, rules of version 2 | Factors of version 2, rules of version 1 | **Version 2** |
| --- | --- | --- | --- | --- | --- |
| 2023 to 2026 | 1 | 6.8% (0.57) | 12.8% (1.47) | 3.4% (0.32) | 9.1% (1.10) |
| 2023 to 2026 | 2 | -0.4% (0.03) | 4.2% (0.48) | 5.4% (0.51) | 6.0% (0.73) |
| 2023 to 2026 | 3 | 1.6% (0.19) | 8.8% (1.04) | 4.2% (0.38) | 12.8% (0.84) |
| 2014 to 2022 | 1 | 1.6% (0.19) | 3.5% (0.41) | 3.8% (0.36) | 3.1% (0.38) |
| 2014 to 2022 | 2 | 4.9% (0.44) | 3.2% (0.37) | 1.3% (0.17) | 2.2% (0.28) |
| 2014 to 2022 | 3 | 3.5% (0.33) | 4.9% (0.51) | 4.6% (0.41) | 4.3% (0.48) |

**Answer: the gain came mainly from the rules and not from the new factor.** In 2023 to 2026, the old factors with the new rules had a better Sharpe than version 2 in 2 of 3 groups. We calculated this table after the tests, so it is not a test of its own.

## Is it luck?

**Random dates.** We moved the votes to other dates, 500 times. The table shows the share of these runs that version 2 beats. Below 50% means that the typical random run was better than our system. Proof needs 95%.

|  | Group 1 | Group 2 | Group 3 |
| --- | --- | --- | --- |
| Better Sharpe than | 46% | 24% | 32% |
| Smaller worst drop than | 78.2% | 43.8% | 0.2% |
| All votes together: better Sharpe than | 56% | 19% | 34% |
| All votes together: smaller worst drop than | 85% | 72% | 2% |

In the first two rows, each factor moves by a different time. Then fewer stocks reach +3, so these runs have less money in stocks, and that alone makes their drops smaller. In the last two rows, all five votes move together, to all possible dates. That is fairer.

**Other cut-offs.** Profit per year, with the Sharpe. We chose +3 and 0 on the old stocks, before we had the new stocks.

| Buy and sell at | Group 1 | Group 2 | Group 3 |
| --- | --- | --- | --- |
| +2 and +0 | 9.4% (1.09) | 4.6% (0.54) | 14.0% (0.89) |
| +2 and -1 | 8.5% (0.89) | 7.6% (0.82) | 17.0% (1.02) |
| **+3 and +0** | 9.1% (1.10) | 6.0% (0.73) | 12.8% (0.84) |
| +3 and -1 | 8.8% (0.93) | 7.6% (0.82) | 15.5% (0.97) |

**Answer: we have no proof of an edge.** Another cut-off is better in groups 2 and 3, and we do not switch to it, because that would be a choice with knowledge of the answer.

## Costs and slippage

Profit per year of version 2 if each buy and each sell costs this share of its value, for commission and slippage together. The main test uses 0.10%.

| Cost for each side | Group 1 | Group 2 | Group 3 |
| --- | --- | --- | --- |
| 0.05% | 9.4% | 6.3% | 13.1% |
| **0.10%** | 9.1% | 6.0% | 12.8% |
| 0.20% | 8.6% | 5.5% | 12.5% |
| 0.50% | 7.1% | 3.8% | 11.0% |

The system buys 2.4, 2.6, 2.3 times the account in one year, so the cost of 0.10% takes about 0.5% of profit per year. All buys happened at the open of the trading day after the decision.

## When the limits acted

The month limit stops new buys, but it does not sell. The total limit sells all, waits 21 trading days, and then counts from the new value. So the full loss can pass 20%.

| Group | Day | Limit |
| --- | --- | --- |
| 2 | 2024-04-18 | month loss limit: no new buys this month |
| 2 | 2025-03-11 | month loss limit: no new buys this month |
| 2 | 2026-03-27 | month loss limit: no new buys this month |
| 3 | 2025-03-10 | month loss limit: no new buys this month |
| 3 | 2026-03-06 | month loss limit: no new buys this month |
| 3 | 2026-07-02 | month loss limit: no new buys this month |
| 3 | 2026-08-07 | month loss limit: no new buys this month |
| 3 | 2026-09-15 | total loss limit: sell all and wait |

**The total limit is not a floor.** In group 3, the drop was 20.9% at the close of 2026-09-15. The system sold all, waited, bought again, and reached the worst drop of 21.3% on 2026-11-20.

**Stops.** A stop is far away, so it acts only after a large fall:

| Group | Stock | Bought | Stopped | Loss of the trade | Loss of the account |
| --- | --- | --- | --- | --- | --- |
| 1 | CAG | 2023-01-09 | 2023-03-01 | -12.6% | -1.02% |
| 1 | F | 2023-07-07 | 2023-08-16 | -19.9% | -1.02% |
| 1 | HPQ | 2023-07-20 | 2023-08-30 | -15.0% | -1.01% |
| 1 | THC | 2023-05-08 | 2023-10-12 | -22.3% | -1.01% |
| 1 | AMZN | 2025-01-27 | 2025-03-31 | -17.4% | -1.01% |
| 2 | AFL | 2023-01-04 | 2023-03-15 | -14.7% | -1.03% |
| 2 | MAC | 2023-02-10 | 2023-03-17 | -28.7% | -1.01% |
| 2 | CMG | 2023-05-25 | 2023-09-27 | -11.7% | -1.02% |
| 2 | EIX | 2023-05-04 | 2023-10-02 | -13.4% | -1.01% |
| 2 | SLB | 2023-09-11 | 2023-12-06 | -17.4% | -1.02% |
| 2 | BBY | 2024-10-02 | 2024-11-26 | -16.2% | -1.01% |
| 2 | EIX | 2024-08-13 | 2025-01-08 | -15.9% | -1.01% |
| 2 | TROW | 2024-12-06 | 2025-01-13 | -13.1% | -1.03% |
| 2 | MAT | 2025-03-10 | 2025-04-03 | -19.3% | -1.01% |
| 3 | DE | 2023-01-04 | 2023-05-19 | -14.6% | -1.01% |
| 3 | MKC | 2023-07-03 | 2023-09-27 | -15.0% | -1.01% |
| 3 | FLS | 2024-12-06 | 2025-03-03 | -14.4% | -1.01% |
| 3 | MA | 2025-02-14 | 2025-04-04 | -12.7% | -1.01% |
| 3 | TXN | 2025-07-14 | 2025-07-23 | -14.2% | -1.01% |
| 3 | DG | 2026-01-14 | 2026-03-24 | -20.1% | -1.04% |

# Version 2: each group

Three groups of 29 new stocks. The rules were frozen before the download.

## Group 1, 2023 to 2026, the main result

|  | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- |
| **Version 2** | 9.1% | 7.1% | 1.10 |
| Version 1 | 6.8% | 11.6% | 0.57 |
| Buy and hold | 18.1% | 18.6% | 1.22 |
| Buy and hold, same money invested | 10.3% | 11.0% | 1.22 |

171 trades, 54% won. The 1% monthly target was reached in 52% of the months. Worst trade 1.02% of the account. Better Sharpe than 46% of 500 runs with random dates.

| Year | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- |
| Version 2 | 4.5% | 13.9% | 11.3% | 6.7% |

## Group 2, 2023 to 2026, the main result

|  | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- |
| **Version 2** | 6.0% | 9.2% | 0.73 |
| Version 1 | -0.4% | 16.5% | 0.03 |
| Buy and hold | 14.4% | 15.8% | 1.05 |
| Buy and hold, same money invested | 9.2% | 10.3% | 1.05 |

169 trades, 50% won. The 1% monthly target was reached in 50% of the months. Worst trade 1.03% of the account. Better Sharpe than 24% of 500 runs with random dates.

| Year | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- |
| Version 2 | 3.6% | 13.8% | 2.4% | 4.3% |

## Group 3, 2023 to 2026, the main result

|  | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- |
| **Version 2** | 12.8% | 21.3% | 0.84 |
| Version 1 | 1.6% | 16.3% | 0.19 |
| Buy and hold | 25.7% | 35.2% | 1.08 |
| Buy and hold, same money invested | 14.3% | 20.7% | 1.08 |

169 trades, 46% won. The 1% monthly target was reached in 50% of the months. Worst trade 1.04% of the account. Better Sharpe than 32% of 500 runs with random dates.

| Year | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- |
| Version 2 | 0.0% | 7.2% | 15.1% | 30.7% |

## Group 1, 2014 to 2022

|  | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- |
| **Version 2** | 3.1% | 15.3% | 0.38 |
| Version 1 | 1.6% | 27.7% | 0.19 |
| Buy and hold | 8.2% | 33.5% | 0.53 |
| Buy and hold, same money invested | 5.0% | 20.1% | 0.53 |

324 trades, 42% won. The 1% monthly target was reached in 38% of the months. Worst trade 1.37% of the account. Better Sharpe than 54% of 500 runs with random dates.

| Year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Version 2 | 1.7% | -4.8% | 2.3% | 15.8% | 2.2% | 3.4% | -3.6% | 15.5% | -2.6% |

## Group 2, 2014 to 2022

|  | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- |
| **Version 2** | 2.2% | 15.8% | 0.28 |
| Version 1 | 5.1% | 23.2% | 0.45 |
| Buy and hold | 9.9% | 31.9% | 0.66 |
| Buy and hold, same money invested | 6.2% | 20.1% | 0.66 |

361 trades, 47% won. The 1% monthly target was reached in 34% of the months. Worst trade 1.63% of the account. Better Sharpe than 23% of 500 runs with random dates.

| Year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Version 2 | 3.3% | -12.8% | 6.0% | 8.2% | -1.9% | 12.6% | -2.5% | 18.3% | -7.7% |

## Group 3, 2014 to 2022

|  | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- |
| **Version 2** | 4.3% | 15.7% | 0.48 |
| Version 1 | 3.5% | 21.8% | 0.33 |
| Buy and hold | 10.6% | 35.8% | 0.63 |
| Buy and hold, same money invested | 6.7% | 22.7% | 0.63 |

353 trades, 52% won. The 1% monthly target was reached in 42% of the months. Worst trade 1.68% of the account. Better Sharpe than 45% of 500 runs with random dates.

| Year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Version 2 | 4.3% | -10.5% | 7.1% | 24.9% | -1.5% | 14.6% | -2.6% | 18.4% | -10.2% |

## The 29 old stocks

We used 2014 to 2022 of these stocks to choose the factors and the cut-offs. So this is not a test. Also here, version 2 did not have a better Sharpe than buy and hold.

| Years |  | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- | --- |
| 2014 to 2022 | **Version 2** | 6.0% | 12.9% | 0.63 |
| 2014 to 2022 | Version 1 | 7.7% | 13.3% | 0.71 |
| 2014 to 2022 | Buy and hold | 11.4% | 34.2% | 0.71 |
| 2023 to 2026 | **Version 2** | 9.1% | 9.2% | 1.01 |
| 2023 to 2026 | Version 1 | 5.2% | 14.7% | 0.46 |
| 2023 to 2026 | Buy and hold | 18.5% | 14.8% | 1.35 |

**Random dates:** version 2 has a better Sharpe than only 63% (2014 to 2022) and 14% (2023 to 2026) of 500 runs with votes on random dates.

# Version 1: the first system

It failed its sealed test. All its numbers are also in `BACKTEST.json`.

## Built on: 2014 to 2022

|  | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- |
| **Version 1** | 7.7% | 13.3% | 0.71 |
| Buy and hold | 11.4% | 34.2% | 0.71 |
| Same money | 9.2% | 27.9% | 0.71 |
| Cost of 0.05% on each side | 8.4% | 13.9% | 0.76 |
| Cost of 0.10% on each side | 7.7% | 13.3% | 0.71 |
| Cost of 0.20% on each side | 5.7% | 16.8% | 0.54 |
| Design 1 first design | 7.7% | 13.3% | 0.71 |
| Design 2 serious filings | 4.6% | 22.0% | 0.49 |
| Design 3 votes decide sales | 7.5% | 15.0% | 0.61 |
| Design 4 both | 5.3% | 21.8% | 0.48 |
| Buy and sell at +2/+0 | 5.5% | 23.9% | 0.50 |
| Buy and sell at +2/-1 | 5.8% | 18.6% | 0.52 |
| Buy and sell at +2/-2 | 5.7% | 17.6% | 0.52 |
| Buy and sell at +3/+0 | 6.0% | 15.7% | 0.57 |
| Buy and sell at +3/-1 | 7.7% | 13.3% | 0.71 |
| Buy and sell at +3/-2 | 7.1% | 13.9% | 0.65 |
| Buy and sell at +4/+0 | 4.9% | 17.6% | 0.58 |
| Buy and sell at +4/-1 | 6.1% | 13.5% | 0.69 |
| Buy and sell at +4/-2 | 5.4% | 15.3% | 0.62 |

**Luck test.** The share of 500 runs with votes on random dates that version 1 beats in Sharpe. The last one is for the worst drop. Proof needs 95%.

| Trend | Strength | Dip | Calm | Heartbeat | All five | All five, worst drop |
| --- | --- | --- | --- | --- | --- | --- |
| 50% | 73% | 83% | 81% | 85% | 74% | 99% |

| Target or limit | Rule | Result |  |
| --- | --- | --- | --- |
| Monthly profit | 1% | reached in 50% of 108 months; average month 0.68% | **missed** |
| Loss on one trade | 1% of the account | worst 1.76% | **missed** |
| Loss in one month | no new buys after 3% | worst month 6.3%; the rule stopped new buys 27 times |  |
| Total loss | sell all at 15% | worst drop 13.3% | met |

560 trades, 42% won. Average win 7.4%, average loss -3.5%, average time 35 days.

| Year | Version 1 | Buy and hold | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | **3.2%** | 12.1% | -4.4% | 8.5% | -0.4% | -0.7% | 1.4% | 1.7% | -1.8% | 4.4% | -0.9% | -4.5% | 2.0% | -1.4% |
| 2015 | **-1.4%** | 3.8% | -3.7% | 3.7% | -0.6% | -2.4% | 2.4% | 0.6% | 2.7% | -5.5% | -0.2% | 5.2% | -3.4% | 0.3% |
| 2016 | **2.1%** | 14.2% | -5.4% | -0.3% | 6.0% | -1.4% | -0.1% | 3.0% | 0.2% | -2.5% | 0.8% | -3.3% | 4.3% | 1.3% |
| 2017 | **30.6%** | 24.8% | 2.4% | 4.1% | -3.1% | 1.8% | -2.7% | 3.1% | 4.8% | 1.3% | 0.7% | 7.4% | 4.9% | 2.7% |
| 2018 | **4.3%** | 1.0% | 5.7% | -5.7% | -1.8% | 1.1% | 1.2% | 1.3% | 1.7% | 3.3% | 3.9% | -3.1% | 2.2% | -4.8% |
| 2019 | **17.3%** | 25.9% | 2.5% | 5.1% | 1.0% | 3.8% | -2.7% | 6.0% | 1.9% | -5.3% | 1.0% | -0.8% | 1.9% | 2.2% |
| 2020 | **10.1%** | 8.2% | 0.5% | -6.3% | -1.2% | 0.0% | 1.0% | -1.7% | 0.7% | 6.0% | 0.4% | -2.7% | 9.5% | 4.3% |
| 2021 | **10.2%** | 24.6% | -4.2% | 6.0% | 3.1% | 1.2% | 3.1% | -2.7% | -5.3% | 1.2% | -4.6% | 7.7% | 0.6% | 4.6% |
| 2022 | **-3.1%** | -7.2% | -2.2% | 1.6% | 3.3% | -1.3% | 2.8% | -2.8% | -0.4% | -3.7% | -4.4% | 4.3% | 2.8% | -2.7% |

## Sealed test: 2023 to 2026

|  | Profit per year | Worst drop | Sharpe |
| --- | --- | --- | --- |
| **Version 1** | 5.2% | 14.7% | 0.46 |
| Buy and hold | 18.5% | 14.8% | 1.35 |
| Same money | 15.2% | 12.4% | 1.35 |
| Cost of 0.05% on each side | 6.2% | 14.3% | 0.54 |
| Cost of 0.10% on each side | 5.2% | 14.7% | 0.46 |
| Cost of 0.20% on each side | 4.3% | 15.6% | 0.39 |
| Design 1 first design | 5.2% | 14.7% | 0.46 |
| Design 2 serious filings | 2.0% | 20.5% | 0.23 |
| Design 3 votes decide sales | 13.0% | 14.6% | 0.94 |
| Design 4 both | 7.2% | 16.5% | 0.61 |
| Buy and sell at +2/+0 | 3.7% | 14.8% | 0.35 |
| Buy and sell at +2/-1 | 5.1% | 14.0% | 0.44 |
| Buy and sell at +2/-2 | 7.8% | 14.4% | 0.63 |
| Buy and sell at +3/+0 | 2.5% | 14.8% | 0.26 |
| Buy and sell at +3/-1 | 5.2% | 14.7% | 0.46 |
| Buy and sell at +3/-2 | 4.1% | 14.2% | 0.38 |
| Buy and sell at +4/+0 | 6.3% | 11.5% | 0.64 |
| Buy and sell at +4/-1 | 10.2% | 13.8% | 0.95 |
| Buy and sell at +4/-2 | 10.0% | 14.0% | 0.91 |

**Luck test.** The share of 500 runs with votes on random dates that version 1 beats in Sharpe. The last one is for the worst drop. Proof needs 95%.

| Trend | Strength | Dip | Calm | Heartbeat | All five | All five, worst drop |
| --- | --- | --- | --- | --- | --- | --- |
| 27% | 10% | 18% | 27% | 19% | 4% | 27% |

| Target or limit | Rule | Result |  |
| --- | --- | --- | --- |
| Monthly profit | 1% | reached in 44% of 48 months; average month 0.49% | **missed** |
| Loss on one trade | 1% of the account | worst 1.32% | **missed** |
| Loss in one month | no new buys after 3% | worst month 6.2%; the rule stopped new buys 15 times |  |
| Total loss | sell all at 15% | worst drop 14.7% | met |

306 trades, 43% won. Average win 7.3%, average loss -4.6%, average time 31 days.

| Year | Version 1 | Buy and hold | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023 | **2.2%** | 12.9% | -1.7% | -3.0% | -2.4% | -0.1% | -2.5% | 4.9% | 1.9% | -0.5% | -3.8% | -0.4% | 6.5% | 4.2% |
| 2024 | **19.3%** | 18.3% | 3.2% | 6.6% | 5.1% | -2.4% | 3.4% | -2.0% | 7.4% | 3.2% | 0.1% | -4.1% | 4.4% | -6.2% |
| 2025 | **5.0%** | 28.1% | 9.5% | 1.4% | -5.9% | -6.1% | 1.6% | -2.0% | -0.6% | 1.1% | 3.1% | -0.4% | 5.0% | -1.0% |
| 2026 | **-4.4%** | 14.6% | 3.9% | 4.6% | -3.2% | -2.4% | 0.3% | 0.2% | -0.2% | 1.1% | -5.6% | 2.0% | -0.0% | -4.6% |
