# SUGGESTIONS & CHANGE LOG

_Generated 2026-12-26 21:49:28Z UTC. Source labels in DB: ['kalshi_demo_event_ticker', 'SEED_SYNTHETIC']._

> **DATA PROVENANCE: MIXED** — `SEED_SYNTHETIC` games below are fictional (projections only; seed rows never authorize orders). **10 demo trade(s) are `kalshi_demo`-sourced** and are identified by ticker/strategy in the tables (SH-STRAT-005 market slate, Kalshi DEMO only).

## ROI research suggestions — proposed, not promoted

The [root ROI leaderboard](../ROI_LEADERBOARD.md) and its [pre-registered bootstrap](../ROI_BOOTSTRAP.md) are the evidence sources for these follow-ups. They are research proposals only: **no orders, parameter changes, or live trades are authorized by this section**.

| ID | Proposed improvement | Evidence / falsification criterion | Status |
|---|---|---|---|
| ROI-1 | Collect a larger independent chronological holdout before selecting a gate configuration. | Current leading holdout rows have only 12–15 settled paper positions; require a new frozen run with enough independent events and report the sample size before promotion. | proposed |
| ROI-2 | Investigate the gap between positive model EV and negative/unstable realized per-contract PnL, including drawdown and fee sensitivity. | Reproduce the normal/bootstrap intervals in the ROI JSON; reject any promotion that relies on model EV alone. | proposed |
| ROI-3 | Expand verified coverage for categories with no holdout entries, especially Crypto, without reusing development outcomes for tuning. | Preserve a new independent split and verify each resolution; `n/a` must remain `n/a`, never be converted to zero ROI. | proposed |
| ROI-4 | Retain matched-ticker and YES-only sensitivity checks as mandatory ablations. | Compare strategies on identical tickers, retain ticker-match hashes, and require the conclusion to survive the YES-only sensitivity where available. | proposed |
| ROI-5 | Seek settled, independently verified DEMO evidence before making any live-execution claim. | The historical replay is not a live fill ledger; require a separate demo settlement audit with source timestamps and duplicate-order checks. | proposed |
| ROI-6 | Treat bootstrap intervals as uncertainty diagnostics, not proof of edge. | The frozen bootstrap retains wide intervals and degenerate small-n groups; require a larger independent holdout before promotion. | proposed |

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
