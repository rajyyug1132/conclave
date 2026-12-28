# Backtest report

Made by `python -m fivevotes report`. All results are after costs. No real money.

## Main result: version 2 on 87 new stocks, 2023 to 2026

| Group |  | Profit per year | Volatility | Worst drop | Worst month | Sharpe | Winners** | In stocks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Version 2** | 9.1% | 8.2% | 7.1% | 3.7% | 1.10 | 54% | 57% |
| 1 | Buy and hold | 18.1% | 14.8% | 18.6% | 6.0% | 1.22 | 83% | 100% |
| 1 | Same money* | 10.3% | 8.5% | 11.0% | 3.5% | 1.22 | 83% | 57% |
| 2 | **Version 2** | 6.0% | 8.4% | 9.2% | 4.6% | 0.73 | 50% | 64% |
| 2 | Buy and hold | 14.4% | 13.9% | 15.8% | 5.7% | 1.05 | 83% | 100% |
| 2 | Same money* | 9.2% | 8.9% | 10.3% | 3.7% | 1.05 | 83% | 64% |
| 3 | **Version 2** | 12.8% | 15.8% | 21.3% | 6.4% | 0.84 | 46% | 55% |
| 3 | Buy and hold | 25.7% | 24.2% | 35.2% | 8.8% | 1.08 | 72% | 100% |
| 3 | Same money* | 14.3% | 13.4% | 20.7% | 4.9% | 1.08 | 72% | 55% |

*Buy and hold with the same share of the money in stocks as version 2. The rest is cash. We set this share again each day, without cost, so it has the same Sharpe as buy and hold. **For version 2, the trades that made a profit. For buy and hold, the stocks that rose.

![The value of one dollar in each group](docs/growth.svg)

**What we gave up, and what we got.** Version 2 made less profit than buy and hold. Its volatility, worst drop and worst month were smaller, in all three groups. The main reason is the size of the positions. One trade can lose about 1% of the account, and the stop is far away, so each position is small. Only 55% to 64% of the money was in stocks. The cash missed a strong market, and it also missed the falls.

**What this does not mean.** Version 2 has a better Sharpe than buy and hold in 0 of 3 groups, so it did not pay better for the risk that it took. Buy and hold with the same money in stocks had a smaller worst month in all three groups. So the smaller falls come mainly from small positions. We have no proof of good timing: if we move all votes together to other dates, version 2 has a smaller worst drop than 85%, 72% and 2% of the runs. Proof needs 95%.

**All three groups together,** with equal money in each: version 2 made 9.4% per year with a worst drop of 8.8%. Buy and hold made 19.7% with 18.7%.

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
