# SUGGESTIONS & CHANGE LOG

_Generated 2026-12-26 21:37:16Z UTC. Source labels in DB: ['kalshi_demo_event_ticker', 'SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

Implemented improvements are pre-registered per strategy; rejected ideas stay here with their experiment result so they are not re-tried blindly.
| ID | Suggestion | Rationale | Status | Experiment result |
|---|---|---|---|---|
| 1 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 2 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 3 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 4 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 5 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 6 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 7 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 8 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 9 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 10 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 11 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 12 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 13 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 14 | Test a minimum executable-price floor (>= $0.05) in a v3 gate profile | 1 resolved position(s) entered below $0.05 booked $-1.25. At a 2-cent ask one cent of quote noise is a 50% PnL move; pre-register v3 with a price floor, replay the stored signals through both profiles and compare decisions before adopting | proposed | — |
| 15 | Widen EDGE_VS_MARKET with a price-aware floor for sub-5c quotes | 1 BET signal(s) were priced below $0.05. The >=75% rule lets these through when AGREEMENT fails but EDGE_EV passes; require a larger model-vs-ask gap as price approaches 0 to stop stale-book edges | proposed | — |
| 16 | Fix the binding rejection gate: RISK_LIMITS | 151 rejections blocked by RISK_LIMITS (the largest single blocker). Decide per value-string whether it is a data-quality gap (fix ingestion) or absent edge (do not loosen); see deep_analysis.gate_profile attribution notes | proposed | — |
| 17 | Do not pre-register a post-signal drift strategy yet | only 35% of 55 signaled tickers moved toward the model (mean -0.0034/contract). Price does not yet follow the model in this snapshot; revisit after n>=30 resolved trades rather than fitting noise | proposed | — |
| 18 | Unblock settlement coverage instead of tuning the model | only 2 resolved trade(s) ($-0.59). Calibration, ROI rankings and the exit counterfactual are all starved of outcomes; the highest-value next step is settlement coverage (official finals feed + SH-SETTLE-POLICY-002 closeout on the next Actions cycle) | proposed | — |

## Implemented in v1
- 10 validation gates/signal, >=75% + hard-gate rule, every rejection logged with failing gates.
- Two independent estimators; disagreement is the headline confidence signal; 1-unit ladder de-stakes on disagreement.
- Pinned HCA from measured home-win rate; luck z-score refusal band; rest/B2B/3-in-4 + travel fatigue.
- Injury minutes redistribution + win-prob swing; injury diffing with revision/retrieval times on the Injuries page.
- Tamper-evident hash-chained ledger; picks hashed before tip; pre-registration frozen per strategy.
- Parlays priced at joint simulated probability with naive product printed beside (measured rho).
- Market-anchored prior weighted by measured OOS log-loss; calibration table tracked.
- Projection vs bet dashboard surfaces physically separated; bets surface shows gated trades only.
- Market-derived slate (SH-STRAT-005): real demo events parsed from hashed ticker batches, priced on the executable ask, judged by its own ten gates — the ingested-but-never-traded gap closed.
- Live-position status list (db.OPEN_TRADE_STATUSES): 'accepted' orders now exit, settle and count toward exposure instead of vanishing from the risk math.

## Implemented in v2 (session arena/3210d634, 2026-12-25)
- Standardized 1-unit confidence tiers (1.0/0.5/0.25 units; disagreement+EV driven; Kelly cross-check only) replacing the v1 integer ladder for new signals; strategy IDs versioned to -v2 with fresh frozen pre-registrations (v1 specs retained as audit history).
- Pre-registered exit discipline (exits.py): HARD_STOP / STOP_LOSS $0.10 / THESIS_INVALIDATED EV<0 / TAKE_PROFIT rules evaluated every cycle with logged reasoning, idempotent demo SELLs, realized preliminary-PnL accounting distinct from settlement-to-expiry.
- Parsed official NBA ingest: stats.nba.com traditional+opponent+advanced team pages merged by TEAM_ID, per-game player stats, scoreboardV2+LineScore quarter-consistency verification (verified=1 only when quarters sum to finals).
- Kalshi DEMO market ingest factored into one path used by both collect and live modes (linkage preserved across refreshes); conservative title-based market->game linking (both team names required).
- Totals settlement (over/under vs line, push = no settle) and player-prop settlement from verified player_game_stats rows only; final quarter-consistency verifier shared by ingest and settlement.
- Injury-report payloads stored verbatim content-addressed (SHA-256 filename) with retrieval timestamps in ingestions; diff_injuries() compares consecutive stored reports.
- Canonical savehumanity live-cycle workflow (auth-check first, */15 collect, hourly full live pipeline on the 0-minute); 30 accumulated duplicate workflows from parallel sessions flagged for owner consolidation, not deleted unilaterally.
