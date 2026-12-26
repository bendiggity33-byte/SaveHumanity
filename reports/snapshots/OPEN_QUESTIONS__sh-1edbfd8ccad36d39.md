# OPEN QUESTIONS — ANSWERING THESE MOST INCREASES PERFORMANCE

_Generated 2026-12-26 21:49:30Z UTC. Source labels in DB: ['kalshi_demo_event_ticker', 'SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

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
11. **9-of-10 legs: is last-10 hit rate persistent or noise (multiple testing)?**
   - How to test: Permutation test across all players; apply Bonferroni/BH before any parlay promotion.
12. **SH-STRAT-005 prices every slate event neutral-venue (HCA=0): how much EV does that assumption cost?**
   - How to test: Once an official schedule pins the venue for a slate event, re-simulate the same margins with the cfg-pinned HCA and compare gate pass-rate, EV and realised log-loss on identical demo quotes.
13. **Are the market-slate club codes (Tier-B ESPN) sufficient, or do ambiguous splits hide edge?**
   - How to test: build_market_slate() reports reasons {'club codes ambiguous or unknown', 'no sourced club-code map for league'} per cycle; a league-official abbreviation feed should drive both counters to 0.
14. **Does a Tier-B-ratings model edge survive out-of-sample against Kalshi closing prices?**
   - How to test: Score every SH-STRAT-005 BET with evaluate_predictions() at close_time; promote only if model log-loss stays below the market's on held-out slate events.
15. **Fee assumption: is 7% on p(1-p) accurate vs actual Kalshi fills?**
   - How to test: Compare predicted vs realized fees on demo fills; refit fee_rate from fill data.

## Data-driven prompts from current DB
- Signals logged: 193. Resolved trades: 2 (0 expiry, 2 exit). Open positions: 8. Until resolved n >= 30, threshold tuning is prohibited (overfitting guard in strategies.suggest_strategy_changes).
- Realized PnL is $-0.59 on $4.84 cost basis (ROI -12.2%, win rate 50%). **Question:** which single change (gate set, price floor, sizing tier) moves this ROI the most on the *next* 30 resolved trades? Test with a pre-registered v2 strategy id, never by editing frozen thresholds.
- Binding constraint is gate `RISK_LIMITS` (151 rejections). **Question:** is that gate failing on *data quality* (fixable in ingestion) or on *absent edge* (not fixable by loosening)? Run deep_analysis.gate_profile(): failures that repeat with the same value string are pipeline gaps, failures spread across values are genuine edge gaps.
- 123 signal(s) passed >=7/10 gates yet were rejected. **Question:** would relaxing ONE gate (never PROVENANCE or RISK_LIMITS) have been profitable, or did the failing gate correctly save capital? Track these near-misses to resolution before touching any threshold.
- Price follows the model after the signal in only 35% of 55 signaled tickers (mean -0.0034/contract). **Question:** is the model informative but already priced (no drift), or is the sample too thin/stale to tell? Re-run once the two-sided tick history spans multiple seconds-to-close buckets — a drift strategy must not be pre-registered on a null.
- 18 weather forecast revision(s) are stored but 0 actual observations, so "unexpected weather" cannot be measured yet. **Question:** does a larger |actual − forecast| surprise produce a larger contract move? Needs a live cycle (weather.ingest_nws_actuals) before any SH-STRAT-004 drift variant is pre-registered.
- Exit-rule attribution so far: `THESIS_INVALIDATED` n=1 PnL $0.66; `HARD_STOP` n=1 PnL $-1.25. **Question:** does the exit ladder beat simply holding to expiry? Requires the same positions replayed to settlement on verified finals (counterfactual harness, no new data needed).
- 1 position(s) were entered below $0.05. At those prices a 1-cent move is a >20% PnL swing and quotes are usually stale/thin. **Question:** should a minimum executable-price floor (e.g. >=$0.05) be part of the frozen RISK_LIMITS gate profile in the next pre-registration?
