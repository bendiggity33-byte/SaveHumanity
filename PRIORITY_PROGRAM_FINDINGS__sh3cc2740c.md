# Priority Programme — Findings, Fixes, and Next Checkpoints (session arena/3cc2740c, 2026-12-30)

Scope: Priority-1 trade accounting/settlement, Priority-2 authoritative ROI,
Priority-3 automation safety, Priority-4 reproducibility. Priority-5 data
assessment is measurement-only below. Priority-6 strategy/gate research was
**deliberately not run**: the directive orders it only after accounting is
reliable, and this session found the accounting was not.

## Bottom line

| Priority | Status |
|---|---|
| P1 Fill accounting | **Fixed in code.** Only exchange-confirmed filled quantity settles/exits/realizes PnL. Historical rows are flagged, not rewritten. |
| P2 Authoritative ROI | **Done.** `savehumanity/actual_roi.py` → `reports/ACTUAL_ROI.md`, `data/roi/actual_roi_latest.json`. Actual vs counterfactual never blended. |
| P3 Automation safety | **Done for concurrency/silent failures.** All 60 `contents:write` workflows share one serialization group; masked tests unmasked; pushes fail loud. |
| P4 Reproducibility | **Improved.** Per-game derived seeds; `n_sims=0` guards; OOS look-ahead guard. Wall-clock pipeline timestamps remain by design (live system). |
| P5 Verified data | **Assessed, not sufficient.** Outcomes verified broadly; usable bid/ask history is thin (2.7% of markets two-sided). Details below. |
| P6 Gate research | **Not run** (accounting-first per directive). Instrumented via `actual_roi` breakdowns for the next session. |

## P1 — Trade accounting defects found and fixed

Evidence from the committed DB (`data/savehumanity.db`, sha256 `a831d048…`):
32 trades — 17 `executed`, 10 `resting`, 5 `closed` (stored PnL Σ +$5.95),
**0 settlements rows**. Defects:

1. **Unfilled orders settled at full quantity.** `settlement.settle_ready_trades`
   and `resolution_settlement` settled `contracts × price` for any open status,
   including `resting`/`accepted` (accepted-but-unfilled on Kalshi). All 10
   resting trades happened to be unresolved at snapshot, so no fictitious PnL
   landed — but the path was live.
2. **Fictitious exit booked.** Trade 2 closed with +$0.66 and a **null**
   `kalshi_order_id` on the exit (ledger-verified): seed-mode `apply_exit`
   closed real demo positions at snapshot prices with no exchange sell.
3. **12 trades linked to REJECT signals** (integrated-cycle v1 path), violating
   the BET-only invariant; two of them (`closed`, stored −$2.42) sat inside the
   old realized headline. Duplicate open exposure on 3 tickers.
4. **No fill evidence persisted**: schema had no filled-qty/price/fee columns;
   order-status refresh only watched `resting` rows and promoted on status alone;
   the integrated cycle hardcoded `status='resting'` and discarded the exchange
   answer. No uniqueness guard against duplicate settlements.

Fixes (canonical package only; frozen packs untouched):

- **New `savehumanity/order_lifecycle.py`** — single source of truth:
  lifecycle buckets (rejected / cancelled-unfilled / cancelled-partial /
  submitted-unfilled / partial-filled-open / filled-open / settled / exited),
  `confirmed_fill_contracts()` with explicit basis
  (explicit column > exchange fill_count > executed/filled-status inference >
  legacy realized inference; everything else 0), `classify_order()`,
  `settlement_pnl()` on filled qty only, taker-fee estimates via the published
  schedule (`kalshi_fees__sh22b68fa5.fill_fee_usd`, maker default 0).
- **`db.py`**: `filled_contracts`, `avg_fill_price_usd`, `entry_fee_usd` columns
  + idempotent migration; unique index on `settlements(trade_id)` (created only
  when existing data has no duplicates; otherwise a limitation is logged);
  `canceled` added to closed statuses; **`checkpoint_db()`** verified-backup
  primitive (online backup + row-count + ledger-chain verification).
- **Settlement** (`settlement.py`, `resolution_settlement.py`): settles only
  confirmed filled quantity; zero-fill orders are blocked and audit-logged
  (`settlement_blocked_unfilled` ledger entry, once per trade); partial fills
  settle partially with the remainder called out in `exit_reason`; claims are
  atomic (`UPDATE … WHERE status=<as-read>`) so concurrent writers cannot
  double-settle; planner surfaces `SKIP_UNFILLED`. Cancelled-but-partially-filled
  rows remain settleable positions.
- **Exits** (`exits.py`): unfilled entries defer in **every** mode; a live SELL
  closes only on confirmed sell fill (`EXIT_SUBMITTED_UNFILLED` otherwise — the
  trade stays open, no PnL); non-live modes can no longer locally close
  `kalshi_demo` trades (`EXIT_DEFERRED_NO_CLIENT`) — only mock-source trades
  close locally, labelled simulated. Exit PnL is computed on filled quantity;
  estimated entry/exit fees are recorded in the ledger. Status refresh covers
  **all** open statuses, records `filled_contracts`, and no longer writes off
  partially-filled cancellations as `unfilled_canceled`.
- **Placement sites** (`pipeline.py`, `market_slate.py`, `cycle__sh9531e0ea.py`):
  record exchange status + fill_count + fee estimate at insert; duplicate
  `client_order_id` inserts are caught and counted
  (`duplicate_orders_prevented`) instead of crashing the cycle. The integrated
  cycle no longer hardcodes `resting`.
- **`MockKalshiTransport`**: default now honestly rests orders unfilled
  (`fill_count 0.00`); `immediate_fill=True` opts into filled mocks for tests
  that need a confirmed position. Production code no longer pretends.

Historical rows were **not** rewritten. The committed DB still lacks the new
columns until something opens it read-write (migration is idempotent and
runs on `db.connect`); `actual_roi` reads it read-only and flags every
legacy-inferred fill.

## P2 — Authoritative ROI (measured on the committed DB)

Old implementations audited: `roi_rank.py` (frozen CSV, fee excluded from
stake, MIN_N=10) and `signal_roi.py` (live DB read-only, taker fee in stake,
MIN_N_RANKED=30). Both reproduce their published outputs exactly and agree on
the resolved set (63 signals). Neither looks at fills, so neither can state
actual profitability. They remain research-ranking tools over *hypothetical*
signal value; **`actual_roi` is now the profitability authority**.

Reconciliation of the old headline (all numbers from `reports/ACTUAL_ROI.md`):

| Quantity | n | Gross $ | Net of est. taker fees $ |
|---|---:|---:|---:|
| Old headline (stored settled+closed PnL) | 5 | +5.95 | — |
| **Actual, fill-confirmed** (new §1) | 5 | **+5.95** | **+4.93** (fees est. $1.02) |
| Actual, clean subset (no provenance defects) | 2 | +7.71 | +7.22 |
| ↳ excluded: trade 2 (exit with no exchange order) | 1 | +0.66 | — |
| ↳ excluded: trades 21/24 (REJECT-linked) | 2 | −2.42 | — |
| Settleable backlog (filled, exchange-resolved, unsettled) | 8 | +2.29 at filled qty | not yet actual |
| Counterfactual accepted BET signals (§2, per-contract) | 12 | +1.44 | +1.27 (hypothetical) |
| Counterfactual rejected signals (§3, per-contract) | 51 | −2.14 | −2.92 (hypothetical) |

Execution bridge (§4): BET-linked trades ordered 406 ctr, confirmed-filled
401 ctr (98.8% — legacy status inference; basis flagged per trade); as-sized
counterfactual on attempted signals +$12.55 gross vs actual-on-BET +$8.37 →
measured execution gap $4.18; estimated fee drag 17.2% of actual gross.
Signals: 351 total = 63 resolved (12 BET + 51 REJECT) + 64 ticker-synthetic +
224 unresolved. (128 signals sit on `SEED_SYNTHETIC` games; 64 of them carry
real tickers and enter counterfactuals only, labelled hypothetical.
**No synthetic result is presented as profitability anywhere in §1.**)

## P3 — Automation safety

88 workflows audited; 60 have real `contents: write`. Before: 24 had **no**
concurrency group, 28 had unique groups (2 with `cancel-in-progress: true`,
one of them writing `data/savehumanity.db`), only 8 shared `savehumanity-write`.
After: **all 60 share `savehumanity-write` with `cancel-in-progress: false`**
(52 files changed; YAML re-validated). Silent-failure fixes:

- `canonical-cycle__sh98297a21.yml` and `sh-38396c98-kalshi-reconcile…`:
  `pytest … | tail` now runs under `set -o pipefail` (was exit-0 masked).
- `pipeline.yml`: push retry loop now **fails loud** (`::error::` + exit 1)
  instead of warn-only — a run whose DB updates never land is now red.
- `h4f5a488e23a__daily_pipeline.yml`: unit tests no longer `continue-on-error`.
- Pinned by `tests/test_workflow_guards__sh3cc2740c.py`.

Remaining risks (documented, not hidden): `git add -A` still used by several
frozen session workflows (low risk under serialization + fresh checkouts, but
should be scoped); shared-group pending semantics can supersede a queued
scheduled run (acceptable: next schedule refreshes); no per-run completion
report artifact yet — `checkpoint_db()` is the recovery primitive to build on.

## P4 — Reproducibility

- `derived_seed(master, league, game_id)` (SHA-256) in `simulation.py`; the
  pipeline and market slate previously replayed **one shared seed for every
  game** (perfectly correlated MC streams). Now independent per game, still
  deterministic from `cfg.rng_seed` + identity. `simulate_game` records its seed.
- `n_sims >= 1` enforced in `simulate_game`, `simulate_player_prop`,
  `price_parlay_copula`, `simulate_margin_mc` (zero-sim used to fake p=0.5 or
  divide by zero).
- `_oos_evaluation` now excludes simulations stamped at/after tip (look-ahead
  via post-tip `team_stats`) when tip time is parseable.
- Not changed: pipeline timestamps are wall-clock (live system semantics);
  reproducibility contract = same DB snapshot + same params ⇒ same outputs.
  `actual_roi` is byte-stable given same DB + `--as-of` (tested).

## P5 — Verified historical data (measurement, 2026-12-30)

`market_resolutions` (outcomes verified): Economics 868, NBA 649, NFL 635,
NCAA W Basketball 634, NCAA M Basketball 622, NCAA Football 565, Other 494,
Crypto 137, Esports 89, Weather 40, NHL 35, Perps/Futures 9 (total 4,777).

Price/quote depth is the binding constraint: 71,276 price ticks over 28,259
tickers exist, but only **2,540 of 92,436 markets (2.7%) have a stored
two-sided quote**. Signals exist only for NBA (319), NFL (16), NCAA M
Basketball (16).

| Category | Outcomes | Bid/ask history | Signals | Verdict |
|---|---|---|---|---|
| NBA | 649 | sparse ticks | 319 | Only category with end-to-end evidence |
| NFL / NCAAF / NCAAM / NCAAW | 635/565/622/634 | largely absent | 16 / 0 / 16 / 0 | Outcomes verified; price history needs collection |
| Economics / Crypto / Other | 868/137/494 | largely absent | 0 | Outcomes verified; no strategy evidence yet |
| Weather | 40 | absent | 0 | Thin; needs collection |
| Elections / politics / mentions / commodities / finance / companies | within 'Other' at best | absent | 0 | **No verified coverage — do not claim anything** |

## P6 — Gate/strategy research: not run

By design (accounting first). The instrument now exists: `actual_roi`
breakdowns by strategy/category/league/entry-price/gate-count for actuals and
both counterfactuals. Current actuals are too sparse for threshold inference
(gates-passed 7→n=2, 9→n=3); counterfactual-accepted gate buckets (8→n=3,
9→n=8, 10→n=1) are likewise tiny. The 75% gate threshold was **not** evaluated
this session; no conclusion is drawn.

## Tests

- Baseline before edits: full suite exit 0 (twice, ~132–133s).
- New regression suites: `tests/test_fill_accounting_actual_roi__sh3cc2740c.py`
  (21 tests), `tests/test_workflow_guards__sh3cc2740c.py` (5 tests).
- Legacy tests deliberately updated to the corrected contract (fixtures now
  represent confirmed fills; unfilled-block assertions added):
  `test_open_position_statuses__sh685652bf.py` (rewritten),
  `test_exits_tiers_official_ingest__sh3210d634.py`,
  `test_canonical__sh98297a21.py`, `test_defects_108_111__sh0b44cda2.py`,
  `test_multileague_resolution_weather__sh4b843912.py`,
  `test_resolution_ingest__sh5b82e809.py`,
  `test_sh05e83428_canonical_and_research.py`. Losing/old expectations were
  changed openly with in-file rationale, not deleted.
- `file_registry.json` regenerated via `savehumanity.ids.write_registry`
  (sanctioned procedure in the registry tests).
- **Final full suite: exit 0** — 1,989 tests collected (26 new), same
  skip/xfail profile as baseline. Targeted suites were run after every change.

## Files changed

New: `savehumanity/order_lifecycle.py`, `savehumanity/actual_roi.py`,
`tests/test_fill_accounting_actual_roi__sh3cc2740c.py`,
`tests/test_workflow_guards__sh3cc2740c.py`, `reports/ACTUAL_ROI.md`,
`data/roi/actual_roi_latest.json`, this file.
Modified: `savehumanity/db.py`, `settlement.py`, `resolution_settlement.py`,
`exits.py`, `pipeline.py`, `market_slate.py`, `cycle__sh9531e0ea.py`,
`kalshi_client.py`, `simulation.py`, `simulator.py`, `models.py`;
7 test files (above); 52 workflow files; `file_registry.json`.
Demo-only safety untouched; no credentials/config changed; committed DBs
untouched (read-only throughout; sha256 unchanged).

## Next checkpoints (exact)

1. **Backlog settlement rehearsal on a copy**: copy `data/savehumanity.db`,
   open read-write (migration), run `settle_ready_trades` +
   `settle_from_resolutions(dry_run=False)`; expect 8 backlog trades settled
   (+$2.29 at filled qty) and 8 new `settlements` rows. Then checkpoint the
   real DB with `checkpoint_db()` before applying there.
2. **Exchange reconciliation**: on a secrets-capable runner, run
   `exits.reconcile_demo_orders` against demo balances/positions and compare
   fills/fees to the ledger (impossible from this sandbox by design).
3. **REJECT-linked trade provenance**: find which path wrote trades
   18/20–24/27–32 against REJECT signals; add a BET-only DB invariant test.
4. **Duplicate-exposure policy** for the 3 tickers with two open trades.
5. **P6 gate tournament** on execution-adjusted, out-of-sample basis
   (1–10 gates; 75% threshold vs alternatives; preserve losers).
6. **P5 collection**: bid/ask history for NFL/NCAA/Economics; series discovery
   for elections/politics/mentions/commodities before any coverage claim.
7. Scope `git add -A` in frozen workflows; add completion-report steps.

Checkpoint to resume from: this file + `reports/ACTUAL_ROI.md` §5.
