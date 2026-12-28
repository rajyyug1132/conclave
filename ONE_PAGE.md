# Conclave on one page

Live demo: https://conclave-votes.vercel.app

**Design.** Five simple factors vote +1, 0 or -1 on each US stock: trend, strength, dip, calm, and our own filing heartbeat (many unplanned SEC reports are a warning). At +3 or more, buy. At 0 or less, sell. We decide after the close, trade at the next open, and pay 0.1% for each buy and each sell.

**Result of version 3: no proof of an edge, but smaller losses than buy and hold in the crash.** We froze the rules, pushed them to GitHub, and tested them one time on 87 new stocks in 2007 to 2013. The votes beat 86% of 1,642 runs with moved dates, and proof needs 95%. The worst drop was 15.2%, 16.3% and 14.9% in three groups, and our line was 20%. Buy and hold dropped 52% to 65%. All groups together made 4.1% per year against 8.4%.

**How we got here.** Version 1 failed: in its sealed years, 2023 to 2026, it made 5.2% per year against 18.5%, with almost the same worst drop. Version 2 got new rules and 87 new stocks: 9.4% against 19.7%, with about half of the worst drop, but a lower Sharpe. In one group, two stocks made 92% of its profit. So version 3 limits each stock and each sector.

**Risk rules of version 3.** One trade can lose about 1% of the account, with costs. At most 12 stocks, 10% in one stock and 25% in one sector at a buy. No new buys after a 5% loss in a month. 10% below the highest value, new buys are half size. 20% below, sell all and stay out.

**Limits**

- Version 3 missed the recovery. In 2009, buy and hold made 20% to 43%, and version 3 made 2% to 4%.
- The new limits did not make a better system. The same factors with the rules of version 2 made 6.1% per year, with a better Sharpe in all three groups. Two partial sales and the 20% limit never acted, so this test says nothing about them.
- No factor helped in all three groups, and strength made the result worse in all three.
- Only companies that still exist are in the test, so 2008 looks better than it was. The industry codes are from today. One market, daily prices.
- We and the AI knew that 2008 was a crash, and a reviewer tried these rules on 2014 to 2026 first. We would not trade this system.

**Left out, and why.** Short selling and borrowing (too much risk). Fitted weights and machine learning (too easy to fit the past). News text (slow to check for future leaks). Volume and market regime (tested alone, and both had a negative score).

**AI log**

- *What we used AI for:* An AI assistant wrote the code, the tests, the page, the video and the first text of all documents. It proposed the factors, also the heartbeat, and the rules of versions 1 and 2.
- *What it got wrong:* It joined five factors without a test of each one alone. It said that version 1 protects money, and the sealed test showed that this was wrong. Its first documents did not say that version 2 has a lower Sharpe than buy and hold, that two trades made group 3, or that the gain came from the rules and not from the new factor. It wrote that the size does not use the open price, but it does. It called the heartbeat our own idea without a search, and a close idea was published in 2017. It first gave a wrong reason for the missed recovery of 2009. One of its five predictions for version 3 was wrong.
- *What Yyug changed or rejected:* He chose this problem against the advice of the AI, and the US market. He asked for a plan and a sandbox test before the real code. He ordered version 2 after the failed test, and chose the name. He asked two other AI reviewers to act as strict judges. We checked each point in the data, and some were wrong. An AI reviewer proposed the rules, the pass lines and the test years of version 3, and the push before the download. Yyug first wanted to change the frozen files. He accepted the advice not to do that, and decided to build version 3.
