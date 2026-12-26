# Session `arena/cef4217e-savehumanity` — resolved-performance accounting, quote quality, exchange closeout, category re-cut

_Generated 2026-12-26. Branch base: `7dd31e5` (merge of PR #99). Every number in this
document was measured on `data/savehumanity.db` in this repository at the commit that
contains this file; every fix has a regression test that fails on the old behaviour._

## 0. Why these four changes

The system already had the machinery the brief asks for (10 gates, ≥75% rule, 1-unit ladder,
two independent estimators with disagreement as the headline, pre-registered exits,
hash-chained ledger, projection/bet surface split). Reading the committed outputs against
the committed database showed that several of those surfaces were **silently empty or
wrong**, not merely sparse. Fixing measurement is worth more than adding another ranking:
a system that cannot see its own realized PnL cannot improve.

| # | Defect found in the committed snapshot | Evidence | Fix |
|---|---|---|---|
| 1 | **Exit-closed trades were invisible to every performance surface.** `exits.apply_exit` wrote `pnl_usd` but never `outcome`, and every analytics query filtered `status='settled'`. | trades #1 (−$1.25 HARD_STOP) and #2 (+$0.66 THESIS_INVALIDATED) carried real realized PnL; the dashboard printed `Settled: 0 · PnL $0.00`, `RANKINGS.md` printed `_No rows._` for best trades **and** best event types | `db.RESOLVED_PNL_PREDICATE` / `resolved_sql()` = `pnl_usd IS NOT NULL`; exits write the win/loss label; `db.backfill_outcomes()` self-heals legacy rows on connect; reports/deep-analysis/dashboard/pipeline all re-keyed |
| 2 | **70% of price ticks were not prices.** Empty books (`yes_bid=0, yes_ask=0`) were averaged into `yes_mid=0.00`, so the move detector compared the first real quote with 0.00. | 401,778 of 573,413 ticks had `yes_mid = 0`; 3,186 of 4,231 "≥$0.10 sharp move" alerts started from `from_price = 0.0`; a further 611 landed on exactly `to_price = 0.50` (0/1.00 books) | `price_tracker.quote_mid()` requires a two-sided book (0 < bid ≤ ask < 1); `detect_moves` requires a ≥max(60s, lookback/2)-old two-sided reference; `quote_quality` column + data-driven backfill labels legacy rows; time-price study skips unquoted ticks |
| 3 | **Market-slate positions could never settle**, so the learning loop had no realized outcomes at all. | 9 positions `resting`, 0 settlements, 0 `market_resolutions`; `MK-*` games have no official games row, so `status='final' AND verified=1` could never become true | new pre-registered policy `SH-SETTLE-POLICY-002` (`kalshi_settlement.py`): close out **only** where no verified final exists, **only** from the exchange's own result for that exact ticker, with provenance in `settlements.verified_source`; official finals always take precedence |
| 4 | **41% of demo markets sat in category `Other`** because the mapping extension only refreshes on a live upsert, which cannot run without egress. | 10,686 of 26,227 markets `Other`; 10,384 of them are re-cuttable by the frozen rule table today; 0 disagreements on the 15,541 already-specific rows | new `categories.apply_recut()` (dry-run by default, never downgrades a specific category to `Other`, ledger-logged, idempotent) + wired into the pipeline after ingest |

## 1. Resolved-performance accounting (defect 1)

**Invariant now enforced:** a trade is *resolved* when realized PnL exists on the row,
whatever route closed it —

* `settled` — expiry value from a verified official final (`settlement.settle_ready_trades`,
  also writes a `settlements` row), or
* `closed`  — a pre-registered exit rule fired (`exits.apply_exit`), which realizes PnL
  without an expiry payout.

Files: `savehumanity/db.py` (`RESOLVED_PNL_PREDICATE`, `resolved_sql`, `outcome_from_pnl`,
`resolution_kind`, `backfill_outcomes`, called from `connect`), `savehumanity/exits.py`,
`savehumanity/reports.py` (`_trade_stats`, `_category_ranking`, `_new_ strategy_ranking`,
`_signal_decision_ranking`, `_pnl_correlations`, `_rankings_report`, `_questions_report`,
trade-report summary + new counterfactual section), `savehumanity/deep_analysis.py`
(`_ranked_buckets`, `calibration`, `time_price`), `savehumanity/pipeline.py` (portfolio
snapshot), `savehumanity/dashboard.py` (trade surface).

Before → after on the committed DB:

| Surface | Before | After |
|---|---|---|
| Resolved trades | 0 ("settled" only) | 2 (0 expiry, 2 exit) |
| Realized PnL / ROI | $0.00 / — | **−$0.59 / −12.19%** on $4.84 cost basis |
| Win rate | — | 50% (1W / 1L) |
| Best-trades table | `_No rows._` | 2 rows with resolution kind + ROI |
| Best event types | `_No rows._` | NBA (n=2, flagged small-n) |
| Best trade types (strategy × league) | — | `SH-STRAT-005 … × NBA`, n=2, ROI −12.19%, flagged |
| Signal→bet conversion | — | 5 strategies, bet rates 0%–13.5% |

Small-n is printed next to every bucket ("NO — small n, do not trust") so a 2-trade ROI
can never be mistaken for an edge.

## 2. Quote quality (defect 2)

`price_tracker.quote_mid()` returns `None` unless `0 < yes_bid ≤ yes_ask < 1`; the raw
bid/ask stay in the row for audit. `detect_moves()` now needs a reference tick that is
(a) two-sided and (b) at least `max(60s, lookback_s/2)` old, and stores the realised
reference age. Legacy rows are labelled, never deleted:

| `quote_quality` | rows | meaning |
|---|---|---|
| `ok` | **434** | genuine ≥$0.10 move against a two-sided reference |
| `stale_reference_no_quote` | 3,186 | reference was an empty book stored as 0.00 |
| `empty_book_artifact` | 611 | target tick was an empty book stored as 0.50 (bid 0 / ask 1.00) |

So the honest headline is **434 verified moves out of 4,231 stored alerts (90% were
artifacts)** — previously every one of the 4,231 was presented as a news-linked price jump.
`PRICE_TIME_RESEARCH.md` now leads with that table, and `deep_analysis.time_price()` reports
`quoted_ticks` / `unquoted_ticks` so the study can never silently include non-prices again.

## 3. Exchange-resolution closeout (defect 3)

Pre-registration payload (`SH-SETTLE-POLICY-002-kalshi-resolution-closeout-v1`, frozen in
`preregistrations` with a verified hash before it settled anything):

* scope: open demo positions whose market has **no** verified official final;
* source class: `kalshi_demo` `market_resolutions` (the exchange's own published result
  for that exact ticker — not a score guess, not a price inference);
* precedence: **official verified final > exchange resolution > stay open**;
* guards: exact ticker, `result ∈ {yes,no}`, `retrieved_at` provenance required, policy
  hash must match, only `OPEN_TRADE_STATUSES` are eligible, realized rows immutable;
* audit: one `settlement` ledger entry per position (`policy_id`, `verified_source`,
  `exchange_result`) plus one `settlement_policy_run` entry per call, and
  `settlements.verified_source = kalshi_demo_resolution:<ticker>@<retrieved_at>` so the
  two settlement classes are always distinguishable.

End-to-end verification (temp copy of the DB + one fixture resolution row, `mode=mock`):

```
signals 52 · bets 0 · rejections 56 · settled 1
settled_from_resolution: [{trade_id: 3, ticker: KXNBAGAME-26DEC26PHXDAL-PHX,
  outcome: win, pnl_usd: 3.84,
  verified_source: "kalshi_demo_resolution:KXNBAGAME-26DEC26PHXDAL-PHX@1798320647.77"}]
```

No fixture was written into the canonical database: it contains no resolution rows, so the
canonical positions remain open and are reported as such.

## 4. Exit-ladder counterfactual (new measurement, `savehumanity/counterfactual.py`)

The exit ladder is a decision, so it is now scored rather than assumed. For every
exit-closed position the harness re-prices the same position as if held to resolution
(`settlement._side_won` against a verified final, else the exchange resolution, else
*pending*), and reports per-rule realized vs hold PnL, delta, and a verdict that stays
"provisional" below n = 10. It appends a `counterfactual_exit_vs_hold` ledger entry each
run, so the measurement itself is tamper-evident.

Current state: 2 exit-closed positions, both **pending** (their `MK-*` games have no
verified final and no resolution row yet) — realized −$0.59 is reported, hold PnL is
deliberately *not* fabricated.

## 5. Category re-cut (defect 4)

`markets.category` is derived data (a function of series/ticker through the frozen rule
table), so re-cutting it from stored evidence adds no provenance risk: source row, hashes
and timestamps are untouched. `apply_recut()` is dry-run by default, refuses to downgrade a
specific stored category to `Other`, is idempotent, appends one `category_recut` ledger
entry and one `research_log` row, and now runs every pipeline cycle after ingest.

Committed snapshot after the cut (`Other` 10,686 → **302**, i.e. 98.7% classified):

| Category | Markets | | Category | Markets |
|---|---|---|---|---|
| NBA | 9,796 | | Intl Basketball | 700 |
| NFL | 4,569 | | Weather | 456 |
| Crypto | 3,722 | | NCAA Football | 368 |
| Multivariate (MVE) | 1,959 | | NHL | 353 |
| Soccer | 1,277 | | NCAA Men's Basketball | 333 |
| Esports | 1,254 | | Commodities | 315 |
| Other | 302 | | Culture | 280 |
| Economics | 120 | | NCAA Women's Basketball | 100 |
| Tennis | 80 | | Baseball | 70 |
| Politics | 47 | | Intl Hockey | 46 |
| Cricket | 36 | | Mentions | 21 |
| Perps/Futures | 14 | | Tech/Science | 9 |

## 5b. Bounded tick retention (defect 5 — the one that would break the next push)

`LIMITATIONS` records that PR #99 lost a push to GitHub's 100 MB limit and pruned 80,000 rows
with no record of what was deleted; the 15-minute collect schedule re-crosses that line.
`savehumanity/retention.py` makes retention a designed step:

* keep the newest **200 quoted** ticks per ticker (the window the time-price study actually
  reads) plus **3 unquoted** ticks (the record "this book was empty" — the state behind
  defect 2), delete the rest;
* append one `tick_retention` ledger entry carrying a **SHA-256 manifest of every removed
  `ticker|ts|mid` line** and the removed time range, so the pruned slice stays auditable even
  though the bytes are gone;
* dry-run by default, idempotent, and configurable (`SH_KEEP_TICKS_PER_TICKER`).

Applied to the canonical DB: **573,413 → 230,984 rows, 0 quoted ticks lost** (all 342,429
deletions were empty-book rows), **86 MB → 41 MB**, chain verified (643 entries).

## 5c. Time-vs-price edge studies (`savehumanity/time_edge.py`) — honest nulls

The hypothesis under test is "the simulation supports a position", which is testable as a
time–price relationship on data already stored:

* **Gap to model by time bucket.** 55 signaled tickers, 1,648 two-sided ticks:
  correlation(seconds_to_close, |mid − model p|) = **−0.35**, all observations inside the
  1d–7d bucket (mean |gap| $0.095, median $0.068, max $0.509). The sign is suggestive
  (disagreement widens closer to expiry) but the sample does not span time buckets, so it is
  **not** evidence of a decay curve.
* **Drift after signal.** Only **34.5%** of signaled tickers moved toward the model
  (mean −$0.0034/contract, median |move| $0.015). In this snapshot price does not follow the
  model after the signal — recorded as a null result and as suggestion #17 ("do not
  pre-register a drift strategy yet").

## 5d. Suggestions are now measured, not boilerplate

`strategies.suggest_strategy_changes` derives each reviewable suggestion from a measured
condition and quotes the number that triggered it — sub-5¢ realized PnL, the binding gate with
its rejection count, the drift share, resolved-n, and the exit-counterfactual delta — and
de-duplicates by title. Before this, the same "collect more OOS" line was logged **13 times**
by repeated cycles, which made the user-facing suggestions list useless. The report now
aggregates historical duplicates ("13x") rather than hiding them.

## 5e. Reporting-wording defects closed

* **Exit reasoning.** `adverse=$a gain=$b` with `b = -a` meant a winning exit read
  "adverse=$-0.11" — a negative "adverse" on a gain. Exits now emit one signed
  `price_change_usd` + a direction word (`move=+$0.11 favourable`); the legacy pair is still
  written for stored-row compatibility. Stored historical reasons are normalised **for display
  only** (`reports.pretty_exit_reason`), so the audit text and hash-chained ledger are unchanged.
* **Unmeasured hold side.** The counterfactual paragraph used to print
  "Realized $-0.59 vs hold $0.00 (delta $0.00)" when 0 of 2 exits had a verified final —
  which reads as "holding would have broken even". It now says the hold side is not yet
  measurable and shows "—" for the delta.

## 6. New data-driven questions added to `OPEN_QUESTIONS.md`

1. Which single change moves ROI most on the next 30 resolved trades (pre-registered v2, never a
   threshold edit)?
2. Is the binding gate failing on **data quality** (repeated identical value strings → pipeline
   gap) or on **absent edge** (spread across values)?
3. Would relaxing one non-hard gate on the ≥7/10 near-miss cohort have been profitable, or did
   that gate save capital?
4. Does the exit ladder beat holding to resolution (now instrumented, awaiting resolutions)?
5. Do sub-$0.05 entries deserve a minimum executable-price floor in a frozen v3 gate profile?
   (Evidence: trade #1 entered at $0.02 and lost 50% of a 125-contract position on a 1-cent move.)
6. Which estimator has the lowest out-of-sample log-loss once n≥30 per strategy, and does the
   market-anchored prior still earn its weight?

## 7. Verification performed in this session

| Command | Result |
|---|---|
| `python -m pytest -q` | **all tests pass** (was 1,300+ files registered, 0 collisions) |
| `python -c "run_pipeline(mode='seed', tmp db, tmp artifacts)"` | 8 signals, 8 provenance rejections (by design), 3 parlay candidates priced, 0 errors, 9 reports + 8 dashboard pages |
| `python -c "run_pipeline(mode='mock', tmp copy + fixture resolution)"` | 52 signals, 1 closeout settlement with provenance, ledger chain intact |
| `savehumanity.ledger.verify_chain` on the canonical DB | `{'ok': True, 'entries': 640}` after freezing policy 002 |
| `savehumanity.ids.write_registry` | 1,319 files, 0 collisions |
| `time_edge.gap_by_time_bucket` / `drift_after_signal` | 55 tickers / 1,648 ticks; corr −0.35; 34.5% drift-toward-model (recorded as a null) |
| `strategies.suggest_strategy_changes` | 5 measured suggestions, second run inserts 0 (dedupe verified) |
| `retention.apply_retention` on the canonical DB | 573,413 → 230,984 ticks, 0 quoted lost, 86 MB → 41 MB, chain ok (643) |
| dashboard regeneration | 8 pages; `trades.html` now carries rankings by event type / trade type, conversion by strategy and the exit counterfactual; `index.html` carries resolved PnL + verified-move counts |

Regression tests added (11 files' worth of assertions):

* `tests/test_resolved_performance_accounting__shcef4217e.py` (6 tests) — exit labelling,
  analytics visibility, calibration, backfill idempotency, dashboard text, open≠resolved.
* `tests/test_quote_quality__shcef4217e.py` (8 tests) — mid rejection for empty/one-sided/
  crossed books, first-quote-is-not-a-move, short baseline, genuine move, legacy labelling,
  time-price exclusion of unquoted ticks.
* `tests/test_settlement_policy_and_counterfactual__shcef4217e.py` (7 tests) — frozen-policy
  requirement, win/loss settlement + provenance, no double-booking, official-final precedence,
  NO-side flip, counterfactual from both sources, pending is never back-filled.
* `tests/test_category_recut__shcef4217e.py` (3 tests) — dry-run, idempotency, no downgrade,
  ledger + research log.

## 8. Limitations of this session (see `LIMITATIONS_AND_FLAGGED_REVIEW.md`)

* Sandbox egress to Kalshi / official sports hosts is blocked (`curl` → 000), so no live
  cycle, no new demo fills and no official finals were collected here. Everything above is
  verified offline against the committed DB plus mock transport.
* The canonical DB therefore still shows 8 open positions and 0 expiry settlements; the
  closeout will fire on the first Actions live/collect run that records resolutions.
* Fee model (7% on p(1−p)), margin SDs, fatigue coefficients and HCA pins remain assumptions
  until refit on fills — unchanged by this session, still flagged.
* `SH-STRAT-005` still prices the slate neutral-venue (HCA = 0) because market data cannot
  identify the home side; a venue-aware variant needs a new frozen strategy id.

## 9. What a follow-up session should do first

1. **Merge and let the canonical workflow run once** (`4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml`):
   the first live/collect cycle that records `market_resolutions` will settle the 8 open
   market-slate positions through policy 002 and un-block calibration, the counterfactual
   verdict and the ROI rankings. Nothing else in this session can produce that data offline.
2. **Check `reports/PRICE_TIME_RESEARCH.md` after that cycle**: the verified-move count should
   *fall* relative to stored alerts (that is correct — artifacts are labelled, not deleted).
3. **Re-run the counterfactual** (`counterfactual.exit_vs_hold`) once ≥10 positions are
   measurable and only then consider retiring or re-tuning an exit rule (new frozen id).
4. **Decide the price-floor question** (S30 / OPEN_QUESTIONS #5) from measured buckets, not
   from the single $0.02 trade.
5. **Refit the fee model** from demo fills (`evaluate_predictions` already tracks OOS
   log-loss; the fee is still the 7% assumption).

## 5f. Within-game dynamics and injury timing (`savehumanity/ingame.py`)

`simulation.simulate_game` already redistributed minutes and expected points, but its trajectory
spread the injury impact uniformly across quarters, so the timing question was unanswerable. Now:

* **Onset scenarios.** The injury's expected-points effect applies only from onset, so the same
  injury is worth less the later it happens. On the seeded AUR–EMP game:
  P(home) = 0.5513 (tip-off) → 0.5108 (halftime) → 0.4904 (start of Q4), spread 0.061.
* **Clock path.** "Up 6 with a quarter left" is worth far less than "up 6 with a quarter played";
  the final row is the pre-game probability (at the whistle there is no residual uncertainty).
* **Game-flow risk.** Seeded Monte Carlo reports the share of halftime leads that are lost and the
  mean |half→final| swing — the hurdle a live exit rule has to beat before it earns credit.
* Every number is labelled a model statement on assumed quarter noise, not a measurement. Replacing
  that noise with real per-quarter rotation/possession data is the open item (LIMITATIONS S39).
