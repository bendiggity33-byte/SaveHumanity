# SESSION LOG — Kalshi 4.0 (`arena/e666cf7e-savehumanity`)

**Date:** 2026-12-28 · **Branch:** `arena/e666cf7e-savehumanity` · **Base:** `ad88931`

**Constraint discovered first:** this sandbox has no usable egress to Kalshi,
ESPN, stats.nba.com or api.weather.gov (TCP connects, TLS is terminated). No
live collection or demo order was attempted. Everything below is computed from
committed data, which turned out to be the stronger asset: 491,799 executable
quotes and 152,823 prints over 73.6 hours across 49,476 demo markets.

## 1. Audit of what already existed

* `data/LEDGER.jsonl` — 14,251 tamper-evident entries, chain intact.
* `data/sh8b3f2a9c_8753329b_time_price__full_archive__…jsonl.gz` — 478,565 WS
  rows (quote updates, prints, lifecycle) across 19,205 tickers.
* `data/sh_c57367ad_trades.jsonl` — 32,658 replay trades from an earlier
  momentum/reversion study.
* 390 resolved markets, 74 official NCAAF finals, 11 pre-registrations.
* 10 demo trades in `savehumanity.db` (7 still resting, 2 closed, 1 unsettled).

**Immediate finding on the old data:** the session-3.0 result
"`sharp_reversion_h5` = +0.1339/contract over 8,145 trades" is a **mirror-pair
artefact**. Its momentum twin lost 0.1597/contract on the same 8,145 events.
Two exact mirrors cannot both be profitable; the pair is net −0.026 after
fees. The new `K40-MOM-JUMP-H5` / `K40-REV-JUMP-H5` mirror pair exists
permanently so this class of error is impossible to repeat.

## 2. Built (`kalshi40/`, 15 modules, ~3,600 lines)

archive → labels → events → execution → gates → strategies → backtest →
metrics → sweeps → calibration → prereg → leaderboard → report → cli, plus
`testfixtures.py` and 49 tests in `tests/test_kalshi40_core.py` and
`tests/test_kalshi40_pipeline.py`.

## 3. Defects found by measurement (each fixed and re-verified)

| ID | Defect | How it was caught | Fix |
|---|---|---|---|
| D-40-01 | Per-contract fee inflated ~20× by cent rounding at 1 contract | win rate 3% on *both* sides of every mirror | amortise the ceil at 100 contracts |
| D-40-02 | "5 quotes later" had a 6,755 s median hold | hold-time distribution | wall-clock cap per horizon |
| D-40-03 | One global gate ladder made settlement strategies ungateable past k=2 | settlement ladder collapsed to 0 trades | per-family ladders |
| D-40-04 | Dead 0/1.00 books counted as tradable | 885 "trades" at an ask of 1.00 resolving NO | `Quote.is_sane()` filter in both builders |
| D-40-05 | Settlement sampling put 144 of 197 calibration points on 12 markets | per-market decision histogram | log-spaced lead-time grid |
| D-40-06 | Decision-level binomial tests ignored clustering | 721 decisions from 157 markets = 35 events | event-level table + design-effect report |
| D-40-07 | Leaderboard re-keyed old entries with the new version, deleting history | append-only test | key by each entry's own versions |
| D-40-08 | Tiny samples ranked first | a 3-trade +6% strategy at rank 1 | `MIN_RANK_TRADES = 30`, unranked block |

## 4. Results (universe `u2`, execution `x2`)

* 23 strategies scored: 18 hypotheses, 3 null controls, plus 4 maker twins.
* **0 of 18 hypotheses profitable**; best is `K40-MAKER-FLOW-H5` at −1.8% ROI
  over 2,670 trades, out-of-sample −2.2%.
* Maker execution beats its taker twin consistently (flow: −1.8% vs −5.8%),
  quantifying the spread as roughly 4 points of ROI at these horizons.
* Favourable: `EXTREME-TREND` (−4.2%) beats `EXTREME-FADE` (−45.2%) by a wide
  margin on identical events — fading extreme quotes is the single worst rule
  tested.
* Settlement: 35 independent events after clustering correction. No
  calibration claim is supportable; the report says so instead of inventing
  one.
* Every strategy's direction null p ≈ 1.0: randomising the side on the *same*
  trades does better than the directional rule. The signals are not merely
  unprofitable after costs — they are non-predictive.

## 5. Artefacts

`research/kalshi40/`: `TRADE_ANALYSIS_KALSHI40.md`, `DATA_AUDIT_KALSHI40.md`,
`SUGGESTIONS_AND_IMPROVEMENTS_KALSHI40.md`, `LIMITATIONS_KALSHI40.md`,
`CHECKPOINT_KALSHI40.md`, `leaderboard.json`, `leaderboard_history.jsonl`,
`runs/`, `preregistrations/`, `latest_run.json`.

## 6. Next session, in order

1. `python3 -m kalshi40 all` to confirm reproducibility (must reproduce the
   same numbers on the same inputs).
2. **S-40-01**: extend the maker model to exits (currently exits are taker), and
   verify the maker fee assumption (0.0) against the published schedule.
3. **S-40-02**: grow the resolved-market set — settlement is the only structure
   whose costs allow an edge, and 35 independent events cannot decide anything.
4. **S-40-03**: deflated Sharpe across the roster.
5. Then, and only then, consider new signals. The current evidence says the
   cost structure, not the signal, is the binding constraint at short horizons.
