# OPEN QUESTIONS — answering these significantly increases performance

## Q1: Does estimator disagreement predict losses out-of-sample? (headline confidence validation)
- How to answer: Settled trades: regress outcome on disagreement bucket; report log-loss by bucket weekly.
- Status: open (tracked each run in TRADE ANALYSIS report).
## Q2: What is measured rho for same-game player-prop parlays vs assumed 0.30?
- How to answer: Joint hit rates from settled prop legs in same game; replace default rho with measured.
- Status: open (tracked each run in TRADE ANALYSIS report).
## Q3: How much do 1-hour >=$0.10 sharp moves predict settlement vs merely reflect news?
- How to answer: Time-price series + sourced news timestamps around sharp moves; event-study around move time.
- Status: open (tracked each run in TRADE ANALYSIS report).
## Q4: Does pinning home-court to measured home-win rate beat free-fitted home edge OOS?
- How to answer: Compare log-loss of pinned vs free edge on rolling settled history.
- Status: open (tracked each run in TRADE ANALYSIS report).
## Q5: Do injuries swing same-game win probability within games as scenario model predicts?
- How to answer: In-game win prob before/after injury announcements (injury-time vs price-time alignment).
- Status: open (tracked each run in TRADE ANALYSIS report).
## Q6: Weather: do forecast REVISIONS move Kalshi prices more than forecast levels?
- How to answer: Align NWS forecast issuance/revision timestamps with candlestick price changes.
- Status: open (tracked each run in TRADE ANALYSIS report).
## Q7: Is quarter-Kelly x10 capped at 3 units well calibrated vs flat 1 unit?
- How to answer: Compare ROI/drawdown of flat-1u vs scaled sizing on settled paper trades.
- Status: open (tracked each run in TRADE ANALYSIS report).
## Q8: Which event types (NBA/NFL/NCAAF/NCAAM/NCAAW/weather/crypto/...) have positive OOS log-loss edge?
- How to answer: Rankings table by event type; retire/quarantine persistent negative buckets.
- Status: open (tracked each run in TRADE ANALYSIS report).
## Q9: Does the market-anchored prior (w by OOS log-loss) beat model-only and market-only?
- How to answer: Three-way log-loss race on settled trades.
- Status: open (tracked each run in TRADE ANALYSIS report).
## Q10: Are luck-z outliers (|z|>2) mean-reverting enough to fade, or info?
- How to answer: Forward ROI of bets for/against high-|z| teams.
- Status: open (tracked each run in TRADE ANALYSIS report).
