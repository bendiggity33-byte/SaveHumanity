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

## Evidence classes

- `synthetic_fixture`: deterministic seed data with `seed-fixture://` URLs. It can
  test the mechanism only. It is never official sports data, a live quote, an NWS
  observation, or a verified demo fill.
- `official_verified`: caller-supplied official input with a source URL and payload
  hash. Official paper settlement remains paper performance. Live mode is only a
  read-only evaluation and labels eligible rows `ELIGIBLE_NOT_EXECUTED`.

A row claiming `verified_final=true` must include a valid `final_at` timestamp at or
after tip and after the pre-game evaluation. Missing timestamps, preloaded finals,
and late picks fail closed. The final result of the current row is used only for that
row's later settlement; calibration and home-advantage fitting use outcomes available
at the current row's own evaluation timestamp.

## Input contract

`run_walkforward` accepts an iterable of `Observation` objects or dictionaries. Important
fields are:

- `game_id`, `date`, `league`, `home`, `away`, `market_ticker`
- `market_home_price` in USD (`0 < price < 1`)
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

## Explicit limitations

The included observations, prices, weather revisions, and actuals are synthetic
fixtures. Official NFL/NCAA ingestion, official player game logs, injury-PDF revision
chains, joint 9-of-10 parlay pricing with measured rho, and the other requested
market categories are not implemented by this branch-local harness. No live demo
authentication, order, fill, portfolio update, or verified trade was performed.
Canonical import/registry problems and shared integration outputs remain with their
owners; see `research/arena-4262360a/generated/LIMITATIONS__*.md` and Issue #89.
