# SUGGESTIONS & CHANGE LOG

_Generated 2026-12-29 06:27:43Z UTC. Source labels in DB: ['kalshi_demo_event_ticker', 'SEED_SYNTHETIC', 'espn_scoreboard_tierb']._

> **DATA PROVENANCE: MIXED** — `SEED_SYNTHETIC` games below are fictional (projections only; seed rows never authorize orders). **26 demo trade(s) are `kalshi_demo`-sourced** and are identified by ticker/strategy in the tables (SH-STRAT-005 market slate, Kalshi DEMO only).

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
| 14 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 15 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 16 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |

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

## Implemented in v3 (session arena/385f96db, 2026-12-25) — data-integrity pass
- Killed the dead-book price series: 39,461 of 39,967 stored ticks (97.9%) came from an empty book (bid 0 / ask 0 or bid 0 / ask 100) averaged into $0.00 and $0.50. `record_tick` now stores a mid only when 0 < bid <= ask < 1, and the collector ticks only markets with a live book, counting the rest as a liquidity statistic. Without this, every price-vs-time conclusion was measuring nothing.
- Rebuilt the >= $0.10 move feed: 226 of 240 historical moves (94.2%) were first-quote/empty-book artifacts. Moves now require an established live baseline (>= 600s old, live two-sided book, not the first observation of a short series); suppressed scans are counted in the run summary instead of the feed.
- Added move-provenance auditing (`price_tracker.audit_logged_moves`) so historical rows are classified rather than deleted, and a book-quality audit table in PRICE_TIME_RESEARCH.md + a new dashboard Data Integrity page so the problem is visible instead of silent.
- Added the gate-repair counterfactual (`validation.gate_counterfactual`): reports now state which single gate is binding, what repairing it would unlock, and explicitly refuse to patch the RISK_LIMITS hard gate.
- Added time-to-close volatility buckets (`price_tracker.time_price_decay`) that exclude dead-book ticks, making the price-vs-time hypothesis (convergence as expiry approaches) measurable from the next run on.

## Implemented in v2 (session arena/3210d634, 2026-12-25)
- Standardized 1-unit confidence tiers (1.0/0.5/0.25 units; disagreement+EV driven; Kelly cross-check only) replacing the v1 integer ladder for new signals; strategy IDs versioned to -v2 with fresh frozen pre-registrations (v1 specs retained as audit history).
- Pre-registered exit discipline (exits.py): HARD_STOP / STOP_LOSS $0.10 / THESIS_INVALIDATED EV<0 / TAKE_PROFIT rules evaluated every cycle with logged reasoning, idempotent demo SELLs, realized preliminary-PnL accounting distinct from settlement-to-expiry.
- Parsed official NBA ingest: stats.nba.com traditional+opponent+advanced team pages merged by TEAM_ID, per-game player stats, scoreboardV2+LineScore quarter-consistency verification (verified=1 only when quarters sum to finals).
- Kalshi DEMO market ingest factored into one path used by both collect and live modes (linkage preserved across refreshes); conservative title-based market->game linking (both team names required).
- Totals settlement (over/under vs line, push = no settle) and player-prop settlement from verified player_game_stats rows only; final quarter-consistency verifier shared by ingest and settlement.
- Injury-report payloads stored verbatim content-addressed (SHA-256 filename) with retrieval timestamps in ingestions; diff_injuries() compares consecutive stored reports.
- Canonical savehumanity live-cycle workflow (auth-check first, */15 collect, hourly full live pipeline on the 0-minute); 30 accumulated duplicate workflows from parallel sessions flagged for owner consolidation, not deleted unilaterally.
