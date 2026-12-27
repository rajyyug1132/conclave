# Conclave on one page

Live demo: https://conclave-votes.vercel.app

**Design.** Five simple factors vote +1, 0 or -1 on each stock. The total decides: buy, sell or stay out. All votes have the same weight. We decide after the close, trade at the next open, and pay 0.1% for each trade.

**Version 1 failed.** Factors: trend, strength, dip, calm and our own SEC filing heartbeat, on 29 large US stocks. On 2014 to 2022 it made 7.7% per year with a worst drop of 13.3%; buy and hold had a drop of 34.2%. Then we froze the rules and opened 2023 to 2026 one time: 5.2% per year against 18.5%, with almost the same worst drop.

**Version 2 learned from it.** We tested ten factors alone and kept five by a rule that we wrote first: strength, calm, dip, trend, and profit growth from SEC reports. The votes decide the sales, not a moving stop. We froze it and tested it one time on 87 new stocks in three groups. In 2023 to 2026 it made 9.1%, 6.0% and 12.8% per year. Version 1 made 6.8%, -0.4% and 1.6% on the same stocks.

**Risk.** One trade can lose about 1% of the account, so positions are small and about 40% of the money stayed in cash. So version 2 made less than buy and hold (18.1%, 14.4%, 25.7%), but its worst drop was smaller: 7.1%, 9.2% and 21.3% against 18.6%, 15.8% and 35.2%.

**Limits**
- Version 2 was not better paid for its risk: its Sharpe is lower than that of buy and hold in all three groups. We would not trade it.
- The votes are not proven to predict prices. Runs with random dates do about as well, and the smaller drops come from small positions, not from good timing.
- One market, only companies that still exist, daily prices. Cash earns nothing in the test.
- The AI that wrote the code knows roughly how markets moved until 2026, and we knew the result of version 1. So the tests are not perfectly blind.

**Left out, and why.** Short selling and borrowing (too much risk). Fitted weights and machine learning (too easy to fit the past). News text (slow to check for future leaks). Volume and market regime (tested alone on 2014 to 2022, and both had a negative score). A version 3 (each new try on the same years makes the proof weaker).

**AI log**
- *What we used AI for:* An AI assistant wrote the code, the tests, the page, the video and the first text of all documents. It also proposed the factors, the cut-offs and the plan for version 2.
- *What it got wrong:* It joined five factors without a test of each one alone. It picked the cut-offs by hand, with no plan to report other versions. It proposed three corrections to version 1, and all had a worse Sharpe. It advised us to present version 1 as a system that protects money, and the sealed test showed that this was wrong. Its first documents did not say that version 2 has a lower Sharpe than buy and hold, and that random dates often had smaller drops. Its first page showed votes, but not the measured values behind them.
- *What Yyug changed or rejected:* He chose this problem against the advice of the AI, which preferred the clinical one. He chose the US market. He asked for a plan before any code, told the AI to fix the cut-offs, and asked for a sandbox test first. After the failed test, he asked if this was the best result, and then ordered version 2. He gave the pictures for the design of the page, rejected the first name, and chose Conclave. He ordered the final check that found the two missing facts. He also asked for the exact five values, the volatility and one command for all steps.
