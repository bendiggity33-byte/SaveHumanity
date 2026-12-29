# OPEN QUESTIONS — ANSWERING THESE MOST INCREASES PERFORMANCE

_Generated 2026-12-29 03:25:18Z UTC. Source labels in DB: ['kalshi_demo_event_ticker', 'SEED_SYNTHETIC', 'espn_scoreboard_tierb']._

> **DATA PROVENANCE: MIXED** — `SEED_SYNTHETIC` games below are fictional (projections only; seed rows never authorize orders). **19 demo trade(s) are `kalshi_demo`-sourced** and are identified by ticker/strategy in the tables (SH-STRAT-005 market slate, Kalshi DEMO only).

Each question ships with the exact test already instrumented in this codebase (no question here requires new data collection to *start* answering).
1. **Is estimator disagreement predictive of calibration error?**
   - How to test: Regress |model_p - outcome| on disagreement over settled games; if r is weak, re-weight the staking ladder.
2. **Does the market-anchored blend beat both model-only and market-only log-loss OOS?**
   - How to test: Track evaluate_predictions() weekly; promote blend weights only on held-out games (never in-sample).
3. **Which gate blocks the most +EV signals, and is it data or edge?**
   - How to test: Join REJECT reasons to counterfactual outcomes (would the bet have won?). Loosen only provenance/freshness via better ingestion, never edge.
4. **Home-court: does the pinned HCA stay calibrated as official finals accumulate?**
   - How to test: Re-pin from measured home-win rate each slate; drift >2pp triggers re-estimation review.
5. **Injury swing: do QUESTIONABLE->OUT flips move win prob by the simulated amount?**
   - How to test: Compare injury_diffs timestamps vs price_ticks jumps within 15 min of revision.
6. **Rest/travel: are B2B and travel penalties calibrated?**
   - How to test: Fit penalty coefficients OOS by regression of margin residuals on rest/travel features; current values are documented assumptions.
7. **Parlay rho: does joint-sim pricing beat the naive product out-of-sample?**
   - How to test: Score parlay legs Brier/log-loss for measured joint prob vs naive product on settled parlays.
8. **Weather: what is Δprice per unit NWS forecast revision, and does it lag the forecast?**
   - How to test: revision_event_study() beta + lead/lag scan; lagged response = tradable drift candidate (SH-STRAT-004).
9. **Time-to-close: do prices converge to model prob as seconds_to_close -> 0?**
   - How to test: Bin price-vs-model gap by seconds_to_close decile from price_ticks.
10. **Luck band: do teams outside |z|>2 regress to the mean next 10 games?**
   - How to test: Track forward win% for flagged teams; if no reversion, widen band only via pre-registered strategy v2.
11. **Is Tier-B (ESPN) provenance an acceptable basis for gated DEMO bets, and at what stake cap?**
   - How to test: Source probe from Actions (data/h7e0d2c9a441__source_probe.json): ESPN scoreboards/standings/injuries + NWS + nflverse all return 200; stats.nba.com times out and official.nba.com returns 403. So the first live trade is blocked by a POLICY choice (official-only provenance), not by data availability. Decide explicitly, record it in a pre-registered strategy version, and cap stake on Tier-B regardless.
12. **Which gates are actually the persisted ten?**
   - How to test: validation.py (FRESHNESS..RISK_LIMITS) is persisted to validation_gates; gates.py emits a different G01..G10 set with REST_TRAVEL and no CONCENTRATION/SAMPLE_MC. Only the persisted set can be audited — see Issue #95.
13. **9-of-10 legs: is last-10 hit rate persistent or noise (multiple testing)?**
   - How to test: Permutation test across all players; apply Bonferroni/BH before any parlay promotion.
14. **SH-STRAT-005 prices every slate event neutral-venue (HCA=0): how much EV does that assumption cost?**
   - How to test: Once an official schedule pins the venue for a slate event, re-simulate the same margins with the cfg-pinned HCA and compare gate pass-rate, EV and realised log-loss on identical demo quotes.
15. **Are the market-slate club codes (Tier-B ESPN) sufficient, or do ambiguous splits hide edge?**
   - How to test: build_market_slate() reports reasons {'club codes ambiguous or unknown', 'no sourced club-code map for league'} per cycle; a league-official abbreviation feed should drive both counters to 0.
16. **Does a Tier-B-ratings model edge survive out-of-sample against Kalshi closing prices?**
   - How to test: Score every SH-STRAT-005 BET with evaluate_predictions() at close_time; promote only if model log-loss stays below the market's on held-out slate events.
17. **Fee assumption: is 7% on p(1-p) accurate vs actual Kalshi fills?**
   - How to test: Compare predicted vs realized fees on demo fills; refit fee_rate from fill data.

## Data-driven prompts from current DB
- Signals logged: 297. Settled trades: 0. Until settled n >= 30, threshold tuning is prohibited (overfitting guard in strategies.suggest_strategy_changes).
