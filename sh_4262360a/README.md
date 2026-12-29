# SH-4262360a — paper-only walk-forward research harness

This package is an isolated research mechanism for session `arena/4262360a-savehumanity`.
It is **not** a trading bot, a live dashboard, or a verified Kalshi execution path. It
never sends a REST or WebSocket order and does not use credentials by default.

## Quick start

From the repository root:

```bash
.venv/bin/python -m pytest -q tests/test_4262360a_walkforward.py
.venv/bin/python -m sh_4262360a.cli --mode paper \
  --out-dir research/arena-4262360a/generated
```

The command writes a frozen strategy specification, eight content-addressed Markdown
reports, one machine-readable JSON result, and a content-addressed run summary (ten
generated artifacts). Report/result/run-summary filenames contain the first 16 hex
characters of the SHA-256 of their file contents; the frozen spec filename contains
the first 16 hex characters of its strategy-payload SHA-256. All use Windows-safe
characters. Repeated runs with the same input and seed are byte-identical; `generated_at` is the
maximum valid input `evaluated_at`, not wall-clock time.

## Reproducible ROI reports

From the repository root, run `python3 -m sh_4262360a.roi_analysis`. The read-only
reporter reads frozen result JSON, independently verifies ledger chains and settlement
chronology, and writes root `ROI_LEADERBOARD.md` / `ROI_BY_SIGNAL.md` plus detailed
JSON/Markdown under `research/arena-demo-replay/roi/`. Archived-DEMO paper, official/generic
paper, synthetic fixtures, and verified DEMO fills are separate ranking scopes. A rank
requires at least five eligible settled trades; zero-trade and small-sample rows remain
visible but unranked. The reporter never fetches data or places orders.

## Evidence classes

- `synthetic_fixture`: deterministic seed data with `seed-fixture://` URLs. It can
  test the mechanism only. It is never official sports data, a live quote, an NWS
  observation, or a verified demo fill.
- `official_verified`: caller-supplied official input with a source URL and payload
  hash. Official paper settlement remains paper performance. Live mode is only a
  read-only evaluation and labels eligible rows `ELIGIBLE_NOT_EXECUTED`.
- `kalshi_demo_archive`: persisted Kalshi **demo** quotes. They can be paired with
  an official final for paper research, but are never verified fills or official
  sports statistics.
- `paper`: the paper execution/record class, separate from synthetic-fixture inputs;
  it never implies an order or fill.

A row claiming `verified_final=true` must include a valid `final_at` timestamp at or
after tip and after the pre-game evaluation. Missing timestamps, preloaded finals,
and late picks fail closed. The final result of the current row is used only for that
row's later settlement; calibration and home-advantage fitting use outcomes available
at the current row's own evaluation timestamp. Archived/official adapters additionally
set `result_available_at` explicitly (normally feed retrieval time), so a start-like
`final_at` cannot make a result available early. Verified settlements require both
scores, `final_at >= tip` and after evaluation, and result availability strictly after
tip and no earlier than the claimed final. Invalid chronology fails the freshness gate
and is excluded from settlement and calibration history.

## Input contract

`run_walkforward` accepts an iterable of `Observation` objects or dictionaries. Important
fields are:

- `game_id`, `date`, `league`, `home`, `away`, `market_ticker`
- `market_home_price` in USD (`0 <= price <= 1`; boundary quotes are retained for audit and sizing rejects them)
- `market_away_price` in USD; a NO-side selection without this explicit quote is rejected
- `home_stats` / `away_stats`, using `points_for_per_game` and
  `points_against_per_game`, or totals with `games_played`
- `retrieved_at`, `evaluated_at`, `tip_time`, and (for a final claim) `final_at`
  as epoch seconds or ISO-8601 timestamps
- `verified_final`, `home_score`, `away_score`, `evidence_class`, `source_url`
- optional `spread_usd`, `open_interest`, rest/travel fields, and injury metadata

Prices must already be converted to USD probabilities; this package does not guess
whether an external API supplied cents or dollars.

## Frozen gate policy

Each event receives exactly ten gates. The default frozen spec requires at least 75%
passes and all hard gates. Hard gates are freshness/timestamp integrity, provenance,
Monte Carlo sample quality, injury risk, liquidity, concentration, and risk limits.
Estimator agreement and the luck-noise band are soft gates, so the percentage rule has
a meaningful role. A duplicate, a missing hard-gate input, or an invalid timestamp can
never be overridden by the percentage.

The sizing ladder is standardized in units of 1% of bankroll, capped at one unit per
trade. Contract count is rounded down so notional does not exceed the unit budget.
The approximate fee assumption is logged and must be checked against the current
Kalshi fee schedule before any authorized execution.

## Reports

The generated directory contains:

- `TRADE_ANALYSIS_STRATEGY_RESEARCH`: every evaluation, gate, entry/exit reason,
  concern, paper outcome, and separate verified-demo surface
- `DAILY_SLATE`: daily projection/evaluation and paper-bet surfaces with USD prices
  and seconds to close
- `RANKINGS`: paper trade and event-type rankings with small-sample flags
- `WEATHER_RESEARCH`: per-ticker forecast-revision event windows and prior-only
  actual/forecast comparisons
- `PRICE_TIME_RESEARCH`: per-ticker time/price regression and same-ticker moves of
  at least $0.10, with news links only when supplied
- `SUGGESTIONS_AND_CHANGES`, `OPEN_QUESTIONS`, and `LIMITATIONS`
- `walkforward_results`: JSON records, ledger entries, calibration, and evidence classes

## Archived DEMO replay

`python3 -m sh_4262360a.demo_replay --session-id arena/d0bdd66f-savehumanity \
  --out-dir research/arena-demo-replay` performs a session-scoped, offline, read-only
replay using the persisted full archive, official-final CSV, and
demo-resolution JSONL. It writes frozen specs, chronological evaluations, a
leaderboard, a multi-dimensional `research_comparison.json`/`.md`, source/join
audits, standard reports, and `resume_checkpoint.json`. The comparison keeps
separate ROI, win-rate, calibration, drawdown, risk/reward, gate-configuration,
sport/category, timing, and execution-evidence views; missing samples are
unranked rather than assigned zero performance. Calibration views are post-run
diagnostics over pre-event predictions, not verified out-of-sample calibration.
The adapter streams plain or gzip JSONL, uses explicit team-pair crosswalks, and
never opens a database for writing. No network or order path is used.

The official feed's `date` is start-like and `settled_stamp` is retrieval time;
neither is a verified final timestamp. Entry quotes are strictly before tip and,
when present, resolution detection. Historical statistics/calibration require
retrieval time no later than evaluation. Unknown injury status fails the hard gate;
post-game database open interest is not substituted for pre-game evidence.
Checkpoints bind input/source hashes, strategy hashes, seed, simulation count,
and the replay/engine source hashes. An input or engine mismatch fails closed;
use `--no-resume` to start a fresh run instead of reusing stale metrics.

## Explicit limitations

The default included observations, prices, weather revisions, and actuals are synthetic
fixtures. The optional replay uses the separate archived-demo/official evidence classes
described above. Official NFL/NCAA ingestion beyond the persisted replay inputs, official
player game logs, injury-PDF revision chains, joint 9-of-10 parlay pricing with measured
rho, and the other requested market categories are not implemented by this branch-local
harness. No live demo authentication, order, fill, portfolio update, or verified trade
was performed. Canonical import/registry problems and shared integration outputs remain
with their owners; see `research/arena-4262360a/generated/LIMITATIONS__*.md` and Issue #89.
