# Backtest report

Made by `python -m fivevotes report`. Costs are included. No real money.

## Main result: version 2 on 87 new stocks, 2023 to 2026

| Group |  | Profit per year | Worst drop | Worst month | Sharpe | In stocks |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Version 2** | 9.1% | 7.1% | 3.7% | 1.10 | 57% |
| 1 | Buy and hold | 18.1% | 18.6% | 6.0% | 1.22 | 100% |
| 1 | Same money* | 10.3% | 11.0% | 3.5% | 1.22 | 57% |
| 2 | **Version 2** | 6.0% | 9.2% | 4.6% | 0.73 | 64% |
| 2 | Buy and hold | 14.4% | 15.8% | 5.7% | 1.05 | 100% |
| 2 | Same money* | 9.2% | 10.3% | 3.7% | 1.05 | 64% |
| 3 | **Version 2** | 12.8% | 21.3% | 6.4% | 0.84 | 55% |
| 3 | Buy and hold | 25.7% | 35.2% | 8.8% | 1.08 | 100% |
| 3 | Same money* | 14.3% | 20.7% | 4.9% | 1.08 | 55% |

*Buy and hold with the same share of the money in stocks as version 2. The rest is cash.

**What we gave up, and what we got.** Version 2 made less profit than buy and hold. Its worst drop and its worst month were smaller, in all three groups. The main reason is the size of the positions. One trade can lose about 1% of the account, and the stop is far away, so each position is small. Only 55% to 64% of the money was in stocks. The cash missed a strong market, and it also missed the falls.

**What this does not mean.** Version 2 has a better Sharpe than buy and hold in 0 of 3 groups, so it did not pay better for the risk that it took. Buy and hold with the same money in stocks had a smaller worst month in all three groups. So the smaller falls come from small positions, and not from good timing: 21.8% to 99.8% of the runs with votes on random dates had a smaller worst drop than version 2.

The code does not calculate volatility or Sortino, so we do not state them.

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
