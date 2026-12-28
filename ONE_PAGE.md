# Conclave on one page

Live demo: https://conclave-votes.vercel.app

**Design.** Five simple factors vote +1, 0 or -1 on each stock. The total decides: buy, sell or stay out. We decide after the close, trade at the next open, and pay 0.1% for each buy and each sell.

**Version 1 failed.** Factors: trend, strength, dip, calm and our own SEC filing heartbeat, on 29 large US stocks. On 2014 to 2022 it made 7.7% per year with a worst drop of 13.3%; buy and hold had a drop of 34.2%. Then we froze the rules and opened 2023 to 2026 one time: 5.2% per year against 18.5%, with almost the same worst drop.

**Version 2 learned from it.** We tested ten factors alone and kept five by a rule that we wrote first: strength, calm, dip, trend, and profit growth from SEC reports. The votes decide the sales, not a moving stop. We froze it and tested it one time on 87 new stocks in three groups. In 2023 to 2026 it made 9.1%, 6.0% and 12.8% per year. Version 1 made 6.8%, -0.4% and 1.6% on the same stocks.

**Risk.** From the buy price to the stop, one trade can lose about 1% of the account, so positions are small and about 40% stayed in cash. Version 2 made less than buy and hold (18.1%, 14.4%, 25.7%), but its worst drop was smaller: 7.1%, 9.2% and 21.3% against 18.6%, 15.8% and 35.2%. All groups together: 9.4% per year against 19.7%.

**Limits**
- Version 2 was not better paid for its risk: its Sharpe is lower than that of buy and hold in all three groups. We would not trade it.
- The votes are not proven to predict prices. If all votes move together to other dates, the typical run had a better Sharpe than version 2 in two of three groups, and the smaller drops come mainly from small positions. We have no proof of good timing.
- In group 3, 2 of its 169 trades (WDC and STX) made 92% of its profit.
- The total loss limit starts again after 21 trading days, so it does not limit the full loss to 20%.
- One market, only companies that still exist, daily prices. Cash earns nothing in the test.
- The AI that wrote the code knows roughly how markets moved until 2026, and we knew the result of version 1, also of the design whose fixed stop version 2 uses. So the tests are not perfectly blind.

**Left out, and why.** Short selling and borrowing (too much risk). Fitted weights and machine learning (too easy to fit the past). News text (slow to check for future leaks). Volume and market regime (tested alone on 2014 to 2022, and both had a negative score). A version 3 (each new try on the same years makes the proof weaker).

**AI log**
- *What we used AI for:* An AI assistant wrote the code, the tests, the page, the video and the first text of all documents. It also proposed the factors, the cut-offs and the plan for version 2.
- *What it got wrong:* It joined five factors without a test of each one alone. It picked the cut-offs by hand. Its three corrections to version 1 all had a worse Sharpe. It advised us to present version 1 as a system that protects money, and the sealed test showed that this was wrong. Its first documents did not say that version 2 has a lower Sharpe than buy and hold, that random dates often had smaller drops, that two trades made group 3, or that its stop came from a rejected design that we had already seen win. It wrote that group 3 went "a little past" the 20% limit; in fact, the limit had started again.
- *What Yyug changed or rejected:* He chose this problem against the advice of the AI, which preferred the clinical one. He chose the US market. He asked for a plan before any code, told the AI to fix the cut-offs, and asked for a sandbox test first. After the failed test, he ordered version 2. He gave the pictures for the design of the page, rejected the first name, and chose Conclave. He ordered a check that found the missing Sharpe and random drops, and asked for the exact five values and one command for all steps. Then he asked two other AI reviewers to act as strict judges. The first one found the last three errors. We checked each of their points in the data before we used it, and some points were wrong.
