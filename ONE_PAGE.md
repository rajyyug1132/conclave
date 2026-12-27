# Conclave on one page

Live demo: https://conclave-votes.vercel.app

**Design.** Five simple factors vote on 29 large US stocks. The total decides: buy, sell or stay out. Votes are equal, with no fitted weights. We decide after the close, trade at the next open, and pay 0.1% for each trade.

**Version 1 failed.** Factors: trend, strength, dip, calm and our own SEC filing heartbeat. On 2014 to 2022 it made 7.7% per year with a worst drop of 13.3%; buy and hold had a drop of 34.2%. Then we froze the rules and opened 2023 to 2026 one time: 5.2% per year against 18.5%, with the same worst drop.

**Version 2 learned from it.** We tested ten factors alone and kept five by a rule that we wrote first: strength, calm, dip, trend, and profit growth from SEC reports. The votes now decide the sales, not a moving stop. We froze it and tested it one time on 87 new stocks in three groups. In 2023 to 2026 it made 9.1%, 6.0% and 12.8% per year. Version 1 made 6.8%, -0.4% and 1.6% on the same stocks. The worst drop was smaller than that of buy and hold in all three groups.

**Limits**
- Buy and hold made 18.1%, 14.4% and 25.7%. Version 2 does not beat the market, and we would not trade it.
- The votes are not proven to predict prices. Runs with random dates do about as well. A part of the smaller drop comes from holding cash.
- One market, only companies that still exist, daily prices. Cash earns nothing in the test.
- The AI that wrote the code knows roughly how markets moved until 2026, and we knew the result of version 1. So the tests are not perfectly blind.

**Left out, and why.** Short selling and borrowing (too much risk). Fitted weights and machine learning (too easy to fit the past). News text (slow to check for future leaks). A version 3 (each new try on the same years makes the proof weaker).

**AI log**
- *What we used AI for:* An AI assistant wrote most of the code, the tests, the page and the first text. It also proposed the factors and the cut-offs.
- *What it got wrong:* It joined five factors without a test of each one alone. It picked the cut-offs by hand, with no plan to report other versions. It said that the filing factor counts earnings reports, but the code already excluded them. It proposed three corrections to version 1, and all had a worse Sharpe. It then advised us to present version 1 as a system that protects money, and the sealed test showed that this was wrong.
- *What Yyug changed or rejected:* He chose this problem against the advice of the AI, which preferred the clinical one. He chose the US market. He asked for a plan before any code, told the AI to fix the cut-offs, and asked for a sandbox test first. He asked for the weakest spot. After the failed test, he asked if this was the best result, and then ordered version 2. He gave the pictures for the design of the page. He rejected the first name, "Five Votes", and chose Conclave.
