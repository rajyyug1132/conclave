# Five Votes on one page

**Design.** Five simple factors vote on 29 large US stocks: trend, strength, dip, calm and our own factor, the SEC filing heartbeat. Votes are equal, with no fitted weights. All rules are in one settings file. We used the Dow 30 members of January 2014, so that we do not pick only today's winners. DuPont is left out, because its ticker is a different company after the 2017 merger. We decide after the close and trade at the next open.

**Result.** We built the system on 2014 to 2022: 7.7% per year with a worst drop of 13.3%. Buy and hold made 11.4% with a worst drop of 34.2%. Then we froze the rules and opened 2023 to 2026 one time: **5.2% per year against 18.5%, with almost the same worst drop (14.7% against 14.8%). The system failed its real test, and we would not trade it.**

**What we learned.** The first period made us believe that the votes avoid big falls: 99% of the runs with random dates had a bigger worst drop. In the sealed period, that number was only 27%. Most of the difference in the first period came from one crash: the system sold everything in early March 2020. In the sealed period there was no such crash, and the moving stop sold too early. In the 20 days after a stop, the stock rose 2.1% on average.

**Limits**
- No factor is proven to add profit in either period.
- More than 90% of the sales come from the moving stop. The votes mostly choose what to buy.
- One market, only very large companies, daily prices. Cash earns nothing in the test.
- The AI that wrote the code knows roughly how markets moved until 2026. The sealed years were unseen by the program, but not fully unseen by the AI.

**Left out, and why.** Short selling and borrowing (too much risk for a first version). Fitted weights and machine learning (too easy to fit the past). News text (slow to check for future leaks). Smaller stocks (free data hides the companies that failed).

**AI log**
- *What we used AI for:* Claude wrote most of the code, the tests, the page and the first text. It also proposed the factors and the cut-offs.
- *What it got wrong:* It picked the cut-offs by hand, with no plan to report other versions. It said that the filing factor counts earnings reports, but the code already excluded them. It proposed three corrections, and all had a worse Sharpe. After the first period, it advised us to present the system as one that protects money. The sealed test showed that this was wrong.
- *What Yyug changed or rejected:* He chose this problem against the advice of the AI, which preferred the clinical one. He chose the US market. He asked for a plan before any code, told the AI to fix the cut-offs, and asked for a sandbox test first. He then asked for the weakest spot, which led to the three rejected designs.
