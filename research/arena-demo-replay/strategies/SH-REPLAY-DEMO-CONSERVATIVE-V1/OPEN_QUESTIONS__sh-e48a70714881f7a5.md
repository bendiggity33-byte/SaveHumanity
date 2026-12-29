# OPEN QUESTIONS — ANSWER THESE TO IMPROVE PERFORMANCE

> **PAPER-ONLY WALK-FORWARD RESEARCH — NO ORDERS PLACED.**
> Synthetic fixtures are mechanism tests only. Archived Kalshi DEMO quotes are not official statistics or verified fills; official-final paper settlements are reported separately. Verified-demo performance is zero in this harness because it places no orders.

Strategy: `SH-REPLAY-DEMO-CONSERVATIVE-V1`
Pre-registration SHA-256: `b33a8806ca949204b737b5ffe70567e2ca39b7d1aba0c17755a6d1ba0b78fb3a`
Execution policy: **PAPER_ONLY_NO_ORDERS**
Ledger verification: **{'ok': True, 'entries': 34, 'first_bad_seq': None}**

1. **Does estimator disagreement predict out-of-sample calibration error as settled history grows?**
2. **Does the market-anchored blend beat model-only and market-only log-loss on held-out games?**
3. **Which gate blocks the most positive-EV evaluations, and is the cause missing data or a genuinely thin edge?**
4. **Is the pinned home-win-rate HCA stable when re-estimated from official finals?**
5. **Do injury revisions and unexpected weather produce measurable price responses at verified timestamps?**
6. **Are rest, back-to-back, three-in-four, and travel coefficients calibrated out of sample?**
7. **Does joint parlay pricing with measured rho beat the naive product on settled parlays?**
8. **Do prices converge to fundamental probabilities as seconds-to-close approaches zero?**
9. **Are 9-of-last-10 player results persistent after multiple-testing correction?**
10. **Do actual Kalshi fees match the approximate 7% fee assumption on demo fills?**
11. **Can an authenticated read-only demo check and a verified fill be obtained in GitHub Actions without exposing secrets?**

Current paper sample: 0 settled trades; live threshold tuning remains prohibited until a sufficiently large, official out-of-sample sample exists.
