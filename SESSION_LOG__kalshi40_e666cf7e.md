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

## Session 2 — S-40-01: passive exits, and the maker edge that did not survive

### What changed
| Area | Change |
|---|---|
| `execution.py` | `maker_exit_price` / `maker_exit_fill` — a rest exit fills only on a print at or through the posted price, and only inside `MAKER_EXIT_MAX_PRINTS` (12) |
| `events.py` | `Event.exit_prints` retained per horizon; `MAKER_EXIT_EVIDENCE` flag |
| `strategies.py` | `Strategy.exit_mode`; three new passive round-trip strategies `K40-MAKER2-{FLOW,MOM,REV}-H5` → **26** strategies |
| `backtest.py` | `maker_stress()` + `MAKER_STRESS_SCENARIOS`; both legs charged adverse selection; penalty applied to the *fill*, never to the price the gates see |
| `leaderboard.py` | new status `stress_fragile`, plus the 5-row matrix stored per entry |
| `prereg.py` | execution `x2` → **`x3`** (passive exits + stress list); universe still `u2` |
| `report.py` | §4d maker stress matrix + verdict; headline gains "profitable after stressed fills" and an explicit verdict row |

### The result
Passive round trips look excellent at zero cost — and are an artefact:

| Scenario | MAKER2-REV | MAKER2-FLOW | MAKER2-MOM |
|---|---|---|---|
| base (fee 0, no adverse selection) | **+3.9%** (win 84.7%) | **+2.5%** (win 96.9%) | **+1.8%** (win 84.5%) |
| maker fee at the taker rate | -2.8% | -0.3% | -1.9% |
| 1 tick adverse selection / leg | -1.6% | -1.3% | -1.3% |
| 2 ticks / leg | -7.0% | -5.2% | -4.5% |
| 1 tick + fee | -8.1% | -4.2% | -5.1% |

Trade count is identical in every column (720 / 1829 / 773), so the scenarios are
directly comparable. **Either** assumption alone kills the result; the 85–97%
win rate in the base column is the tell — the model banks the spread on most
trades and hands it back in the loss tail, which is exactly what a passive fill
looks like when queue position and adverse selection are ignored.

Status in the leaderboard: `stress_fragile`. The headline now reads
"profitable after **stressed** maker fills: **0 of 21**".

### Honest status
Still **no edge anywhere**. 0 of 21 hypotheses are profitable under any cost
model that charges something for a passive fill. This is the cleanest negative
result the project has produced: it is not "we could not measure it", it is
"the number is positive only if you assume free, frictionless fills".

### Defects found and fixed this session
| ID | Defect | Fix |
|---|---|---|
| D-40-14 | stress scenarios admitted *different* trade counts (720 → 744 → 772) because the penalty was added to the price before the gates ran | penalty applies to the fill only; gates always see the quoted price |
| D-40-15 | headline counted `stress_fragile` results as "profitable" | separate row + verdict; p-value and OOS rows annotated |
| D-40-16 | freeze test still asserted execution `x2`; the stress list was free text unconnected to the code | test now asserts `x3` **and** that `PR.EXECUTION["maker_stress_scenarios"]` equals `MAKER_STRESS_SCENARIOS` |

### Next session, in order
1. **S-40-02 — grow the resolved-market sample.** 35 independent events cannot
   support a 5-bucket calibration table. Ingest more settled series and re-run
   `calibration.study`; do not tune anything on the current 35.
2. **S-40-03 — deflated Sharpe / multiple-testing correction.** 26 strategies ×
   gates × sweeps is a wide search; the best-of-N ROI needs the Bailey &
   López de Prado haircut before any rank is quoted as skill.
3. **Maker fee verification.** The entire §4d matrix hinges on the maker fee
   being 0 and on the queue being fair. This is flagged VERIFY and can only be
   settled against the live demo API from GitHub Actions.
4. **S-40-04 (new) — queue-position model.** Replace the "filled on any print at
   the level" rule with a depth-aware fill (only fill if the print size exceeds
   our queue position). That is the honest version of the adverse-selection
   penalty used here, and it is the only way the passive case can ever be
   re-opened.


## Session 3 — S-40-03 deflated Sharpe, S-40-04 queue fills, S-40-02 diagnosis

Worked the session-2 next-step list in order, skipping only what cannot run
in this sandbox (live ingestion, demo fee probe — both need GitHub Actions).

### S-40-03 — deflated Sharpe (Bailey & López de Prado), §4e

New `kalshi40/deflated.py`: PSR with the Mertens variance term (raw vs
excess kurtosis pinned by hand-computed tests), `SR0` expected-max under the
null, event-level aggregation (per ticker for settlement strategies,
D-40-06). Wired into `run_strategy` (moments) -> `tournament` (roster N) ->
CLI (re-attach at the full search count **N=366**: ladder levels + sweeps),
persisted per leaderboard entry as `deflated_sharpe`. Analysis only: no
signal, gate or execution change, hence no version bump for this item.

Result: **0 of 26 strategies survive DSR>=0.95** under the primary estimator
(`SR0=1.316`, V = variance of roster Sharpes with >=30 event observations).
The maker trio has PSR-vs-zero ~1.000 but DSR 0.000.

Estimator honesty (measured, not assumed): the first SR0 computed was 2.101
because V included a 2-observation Sharpe (SETTLE-NOFAV) and very negative
losers. V now excludes <30-observation trials. A null-theory sensitivity
variant (V = mean 1/(n-1) = 0.001058, SR0=0.096) would let the trio pass —
the gap is real dispersion between cost structures being absorbed into V.
§4e reports both; the headline "no proven edge" rests on §4d and needs
neither estimator. Defects: D-40-17 (SR0 inflated by tiny-n Sharpes, fixed),
D-40-18 (report referenced `dsr_entries` before definition on first run —
caught by the actual `all` run, fixed and re-verified).

### S-40-04 — queue-position fill scenarios (execution x3 -> x4)

`maker_fill`/`maker_exit_fill` gained `min_volume_through`: a passive fill
needs cumulative print volume at/through the posted price to clear an
assumed queue ahead. Default 0.0 reproduces session-2 fills exactly (base
ROIs byte-identical on re-run: 720/+3.9%, 1829/+2.5%, 773/+1.8%).
`MAKER_STRESS_SCENARIOS` grew 5 -> 9 rows: queue_25/100/400 + queue_100+
1-tick adverse. Queue sizes from the archive print-size distribution
(median 9, p90 ~86 contracts), never from outcomes. Preregistration bumped
to execution **x4** (new digest; 4 preregistrations now verify intact).

Findings (zero fee, zero adverse): queue-100 keeps the trio marginally
positive — REV 112 trades/+0.2%, FLOW 292/+1.8%, MOM 123/+1.0% — on 8-16% of
base trades. Queue-100 **plus one adverse tick** is negative for all three
(-5.3%/-2.0%/-2.2%), and the maker-fee dimension fails independently.
Queue-400 yields ~0 fills for the maker2 pair (both legs gated).

`stress_fragile` is now per-dimension: fee, 1-tick adverse and queue-100
must *each* stay positive (canonical trio, mirrored in leaderboard and
report). Queue rows change the traded set by construction, so their ROI is
not trade-for-trade comparable with fee/adverse rows — the old test
asserting "every stressed ROI <= base" was refined to that invariant
(D-40-19). Archive quotes have no book depth: queue position is inferred
from print volume, flagged everywhere it is used.

### S-40-02 — diagnosis (no offline fix exists)

390 verified labels, all with series objects; **99 have zero quotes** in the
archive. Only 157 tickers reach the settlement universe (721 decisions,
35 independent events). Builder variants measured against the frozen u2
builder: +300s/600s leads +1 ticker; lookback=1 +15 tickers but degrades the
jump window; dense 900s grid +34 tickers with 3x decisions per market.
Conclusion: the ceiling is missing live archiving, not sampling design.
S-40-02 needs the Actions live cycle archiving quotes for markets that will
resolve. Numbers now flow into `audit.settlement_coverage` and DATA_AUDIT.

### Maker fee verification — protocol (Actions only, unchanged blocker)

Read-only demo auth exists (`.github/workflows/demo-auth-check.yml`).
Verifying the assumed 0.00 maker fee needs a small filled demo maker order
and reading the charged fee from the order/position response; that cannot
run here (no egress, no secrets in sandbox) and was deliberately not wired
blind into a scheduled workflow. Flagged VERIFY in LIMITATIONS with the
protocol. Until then every passive number carries the §4d caveat.

### Tests / state

67 kalshi40 tests (13 new in `tests/test_kalshi40_deflated.py`, queue unit
tests in core, freeze test now asserts x4 + queue rule + canonical list);
full repo suite passes; registry rebuilt (2,118 files, 0 collisions).
Board: 45 entries, 12 runs, execution x4, universe still u2.

### Next session, in order

1. **S-40-02 via Actions**: live-cycle quote archiving for soon-to-resolve
   markets, then re-run `calibration.study` on the enlarged sample. Do not
   tune anything on the current 35 events.
2. **Maker fee verification** on the demo API (protocol in LIMITATIONS);
   only then re-quote any passive result without the §4d caveat.
3. **Live-depth check of the queue model**: compare queue-scenario fills
   against real demo book depth (S-40-04 remainder).
4. Keep horizon families as negative control; retire only after a larger
   sample confirms (S-40-05).


## Session 4 — live-collection machinery + read-only demo probe (built, not yet run)

Priority order from session 3, minus what this sandbox fundamentally cannot
do (egress is TLS-terminated; no secrets). Everything below is implemented,
unit-tested offline against fake clients, and smoke-tested for graceful
failure. **None of it has touched the live API yet** — first runs happen
from GitHub Actions.

### `kalshi40/live_collect.py` (S-40-02 engine)

Unsigned public-GET collector appending to the loader's *existing*
canonical files, so collected rows flow into the frozen u2 universe with no
format change: open-market quotes -> poll JSONL, settled markets ->
resolution log (deduped against tickers already logged), public trades ->
new `data/kalshi40_prints.jsonl` (banked; no loader source consumes it yet
— prints can only enter under a future u3 pre-registration). Defensive
parsing for dollar-string vs legacy-cent fields. Scheduled workflow
`.github/workflows/kalshi40-live-collect.yml` (cron :17/:47, shared
savehumanity-write concurrency group, commits back only on new rows).
Local smoke: all three sections fail TLS in this sandbox -> recorded
errors, zero rows written, exit 1. Exactly the designed behaviour.

### `kalshi40/demo_probe.py` (S-40-01/S-40-04 remainders, read-only)

Reuses the legacy battle-tested client (`savehumanity.kalshi_client`:
demo-host assert on every request, Ed25519/RSA-PSS signing). Modes:
`auth` (balance check), `fees` (GET orders settled/executed/resting +
GET /portfolio/fills; aggregates every fee-bearing field actually
returned; maker/taker attribution only from explicit fields/`is_taker`),
`orderbooks` (unsigned depth snapshots for chosen tickers). GET-only by
construction — tests assert the transport saw nothing else. Output is
sanitized aggregates only: no balance figure, no raw payloads, no
credential material (asserted in tests). Manual-dispatch workflow
`kalshi40-demo-fee-probe.yml` publishes `research/kalshi40/demo_fee_probe.json`.
Without env credentials it exits 0 with status `skipped` (smoke-tested).

### Report: §5b category matrix

Pooled descriptive view across the roster (sports + Weather, Crypto,
Economics, Finance, Commodities, Elections/Politics, Politics, Culture,
Mentions, Tech/Science, ...). Headlines: NBA pooled net is the worst
(-$1,285.62 summed across strategies); Elections/Politics best single
strategy (n>=100) is MAKER2-FLOW at +0.8% — a lead, not an edge (still
stress_fragile/DSR-0 overall). Seven archive categories produced **zero
traded events** this run (Baseball, Culture, Finance, Intl Hockey,
Multivariate (MVE), NCAA Women's Basketball, Tech/Science) — named in §5b;
the collector is what fills them in.

### State

75 kalshi40 tests (8 new in `tests/test_kalshi40_live.py`), full suite
passes, registry rebuilt. No roster/universe/execution change: board
results identical (45 entries, 12 runs, u2/x4); only generated reports and
new machinery changed. LIMITATIONS/SUGGESTIONS/CHECKPOINT updated so no doc
claims the probe/collector has run.

### Next session, in order

1. **Dispatch both workflows from Actions** (manual first runs): prove
   commit-back from `kalshi40-live-collect`; read
   `research/kalshi40/demo_fee_probe.json` and settle the 0.00 maker-fee
   assumption from the account's own record. Update §4d constants if the
   measured fee is nonzero (execution bump + new preregistration).
2. Let the collector run on schedule; re-run `calibration.study` once the
   settlement sample grows materially. Do not tune on the current 35.
3. Orderbook depth snapshots -> replace print-volume queue inference with
   measured depth (S-40-04 remainder), under a new execution version.
