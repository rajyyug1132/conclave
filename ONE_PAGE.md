# Five Votes on one page

**Design.** Five simple factors vote on 29 large US stocks. Equal votes, no fitted weights, one settings file. We used the Dow 30 members of January 2014, so that we do not pick only today's winners. DuPont is left out, because its ticker is a different company after the 2017 merger. We decide after the close and trade at the next open.

**Result, 2014 to 2022.** 7.8% per year with a worst drop of 13.3%. Buy and hold made 11.4% with a worst drop of 34.2%. The system protects money; it does not beat the market.

**Limits**
- No single factor is proven to add profit (luck test: 50% to 85%, and strong proof needs 95%).
- 93% of the exits come from the moving stop. The votes mostly choose what to buy, not when to sell.
- One market, only very large companies, daily prices. Cash earns nothing in the test.
- The AI that wrote the code knows roughly how markets moved until 2026. The sealed test is unseen by the program, but not fully unseen by the AI.

**Left out, and why.** Short selling and borrowing (more risk than a first version needs). Fitted weights and machine learning (too easy to fit the past). News text (slow to check for future leaks). Smaller stocks (free data hides the companies that failed). Live trading (the rules forbid real money).

**AI log**
- *What we used AI for:* Claude wrote most of the code, the tests, the page and the first text. It also proposed the factors.
- *What it got wrong:* It first picked the cut-offs by hand without a plan to report other versions. It said that the filing factor counts earnings reports; the code already excluded them. It proposed three corrections (serious filings only, votes decide sales, both), and all three were worse.
- *What Yyug changed or rejected:* He chose this problem against the advice of the AI, which preferred the clinical one. He chose the US market. He asked for a plan before any code, told the AI to fix the cut-offs, and asked for a sandbox test first. He then asked for the weakest spot, which led to the three rejected designs.
