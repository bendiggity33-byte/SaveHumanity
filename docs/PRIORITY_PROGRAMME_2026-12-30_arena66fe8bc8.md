# Priority Programme — findings, changelog, unresolved issues

Session: `arena/66fe8bc8-savehumanity` · Date: 2026-12-30
Directive: SAVEHUMANITY priority engineering directive (P1 accounting →
P2 ROI → P3 automation safety → P4 reproducibility → P5 verified data →
P6 gate research). Demo-only throughout; no real-money path touched;
`ALLOW_REAL_MONEY = False` unchanged.

**How to read this:** every number below is reproducible from the
committed DB by the named command. Unverified items are in
"Unresolved issues", never presented as done.

---

## P1 — Trade accounting & settlement (DONE, verified)

**Bug (critical):** settlement and exits booked P&L on *ordered*
quantity for orders that were merely accepted/resting (unfilled), with
no fill evidence and no fees. On the audited DB that meant 10 resting
orders ($21.96 notional) would have settled at full size, and the 5
historical "closed" exits were booked by a local simulation writing
directly to `trades`.

**Fix — `savehumanity/order_lifecycle.py` (new), the fill-accounting
source of truth:**
- Lifecycle states are now distinct: signal → submitted → accepted/
  unfilled → partially filled → fully filled → rejected/cancelled →
  settled. `classify_trade()` never counts an unfilled order as a position.
- `effective_fill()` precedence: individual `fill_id` rows >
  cumulative order snapshot (`fill_count_fp`) > explicit
  `filled_contracts` > legacy `executed/filled` ⇒ full. Clamped to
  ordered quantity. Fees count **only when exchange-reported**
  (`fee_basis='unknown_not_invented'` otherwise — fees are never invented).
- New `order_fills` table (no `trades` columns added; legacy positional
  inserts preserved). Idempotent recording (`fill_id` partial-unique).
- Settlement (`settlement.py`, `resolution_settlement.py`): unfilled
  orders are skipped (one-time limitation log); partial fills settle
  filled quantity only, minus known fees; conditional UPDATE +
  already-settled guard make duplicate settlement impossible (proven
  by test, including a manual status-reset attack).
- Exits (`exits.py`): live mode defers (`EXIT_DEFERRED_UNFILLED` /
  `EXIT_DEFERRED_NO_CLIENT`) instead of booking a local-only exit;
  sells confirmed-filled quantity only; exit-fill fees deducted when
  reported. Offline seed/mock keeps its historical simulation semantics.
  Cancelled-with-partial-fills stays open as a partial position.
- Fill capture at placement: `pipeline.py`, `market_slate.py`,
  `cycle__sh9531e0ea.py` now record fills from the place-order
  response (live) or explicit zero/mock fills (mock transport now
  reports `"fill_count_fp": "0.00"` — never an assumed fill).
  `maxexec_c57367ad.try_place_demo_order` surfaces `confirmed_fill`.
- `reports.py` cost aggregates now use filled × price.

**Verified accounting on the real DB (32 trades):** lifecycle =
5 closed, 17 fully filled (executed), 10 unfilled (resting). Fill rate
89.1% of ordered contracts (424/476); $21.96 unfilled notional books
zero P&L. The 5 historical closed exits (+$5.95) decompose as:
4 with real exchange sell order ids (+$5.29, fill-unconfirmed) and
1 locally booked with no sell order id (+$0.66, excluded from the
authoritative headline).

## P2 — Authoritative ROI (DONE — one system)

New `savehumanity/authoritative_roi.py` → `reports/AUTHORITATIVE_ROI.md`
+ `data/roi/authoritative_roi_latest.json` (deterministic fingerprint;
`--check` recomputes). It supersedes three conflicting historical
front doors (frozen `roi_rank`, live `signal_roi`,
`roi_rank__sh6cae3694`), which remain as reproducible snapshots of
their own specs but must no longer be quoted as headlines.

Strict separation, never summed:
1. **Actual exchange-confirmed:** headline n=4 (legacy exchange-exit
   tier), net +$5.29 on $12.37, +42.8% (p=0.895 — meaningless at n=4).
   Confirmed-fill tier: n=0 (no pre-fix trade has fill records).
   Known fees on all trades: $0.0000; assumed-taker scenario $4.1836
   (scenario, not booked).
2. **Counterfactual accepted (BET):** n=12 settled, **net
   +$1.27 on $3.73, +34.1%** (p=0.725, not significant).
3. **Counterfactual rejected:** n=51 settled, net −$2.92 on $28.93,
   **−10.1%** (p=0.296, not significant). All 63 settled:
   **−$1.65 on $32.65 = −5.1%**.
4. Breakdowns by strategy/category/league/market-kind/event/price-band/
   gate-count (exact + nested thresholds), Bonferroni-adjusted.
5. Execution-adjusted: fill rate, unfilled notional, known vs assumed
   fees, signal→limit price drift (mean abs $0.047, max $0.47).

**Reconciliation of the old discrepancy:** the three systems agree on
wins and on net (−$1.65); they differed only in fee rounding
(centicent-ceil vs raw) and cost denominator (price+fee vs price).
Bridge printed in the report: canonical −5.1% vs legacy −5.2%.

Calibration (Brier): model 0.2069 vs market 0.2121 (all 63) — model
marginally better than market-implied; neither is good in absolute terms.

## P3 — Automation protection (DONE for locking; see unresolved)

- **Shared write lock:** all 59 git-pushing workflows now serialize on
  `concurrency: {group: savehumanity-write, cancel-in-progress: false}`
  (52 modified, 7 already correct; every file YAML-validated). Before:
  43 had no concurrency block and most others had per-workflow groups,
  so independent scheduled writers (one commits every 5 minutes) could
  race pushes onto `main` — the #182 incident class.
- **No more swallowed pushes:** 5 workflows had `git push || true`
  (silent data loss on rejection). Replaced with a bounded
  fetch+rebase-retry that hard-fails loudly (`::error::` + exit 1).
  (`sh_c57367ad` already retried with a hard final push — left alone.)
- **Checkpoint/recovery:** new `savehumanity/checkpoint.py`
  (`create/verify/restore`, online-backup snapshot + SHA-256 manifest +
  ledger-chain check; restore requires verification and preserves the
  overwritten file). Canonical cycle now takes a pre-run checkpoint and
  uploads it as a workflow artifact (never committed). Verified against
  the real DB: 44.7 MB checkpoint, 3,953-entry ledger chain OK.
- **Tests are blocking** where they already were (canonical cycle +
  `ci.yml` full suite on push); authoritative ROI joined
  `scripts/regenerate_derived_artifacts.sh` (generate + `--check`)
  alongside the three existing ROI gates — all four gates pass.

## P4 — Simulation reproducibility (DONE for canonical paths)

- `simulation.stable_seed()` (SHA-256 → 31-bit) replaces the single
  shared `cfg.rng_seed` per game/per slate ticker; seed recorded in
  simulation notes. Test proves identical output under different
  `PYTHONHASHSEED` values in fresh processes (no salted `hash()`).
- Audited suspects cleared: `research_cycle__sh292edc48` already used
  SHA-256 seeding; `kalshi4.synthetic_gate_experiment` is deterministic
  (fixed default seed; existing test asserts it).
- New Monte Carlo convergence test (nested 2k vs 20k estimates).

## P5 — Verified historical data inventory (inventory DONE; collection open)

From `reports/AUTHORITATIVE_ROI.md` coverage table + DB audit:
- **Evaluable today (≥30 settled signals, ≥10 events): NBA only**
  (63 settled signals, 16 events, 649 resolutions).
- NFL / NCAAF / NCAAM / NCAAW: 565–635 resolutions each exist, but
  **zero non-seed signals were ever emitted** (all 32 league signals
  are `-SEED-` tickers, correctly excluded). Evidence exists;
  signal generation with verified provenance does not.
- Weather: 1,329 markets, 40 resolutions, **zero weather signals ever**.
- Economics/Crypto/Finance/Companies/Culture/Elections/Mentions/
  Commodities: markets/resolutions exist for some; no signals at all.
- `games.verified = 0` for all 94 games → the verified-finals
  settlement path can never fire; only Kalshi-resolution evidence works.
- 160 NBA signals pending resolution (223 total; 63 settled).
- No synthetic row is counted as real anywhere above.

## P6 — Gate research (blocked by sample size — deliberately no changes)

BET settled n=12, REJECT n=51: no gate threshold (75% or any other)
can be justified or refuted at this n (all p ≫ 0.05 after correction).
One lead for future data, **not** an edge: rejected signals priced
≥$0.75 went 9/9 (+28.3%) — n=9, hypothesis only. Losing strategies
preserved untouched. Revisit when settled n ≥ 30 per arm.

---

## Files changed

New: `savehumanity/order_lifecycle.py`, `savehumanity/authoritative_roi.py`,
`savehumanity/checkpoint.py`, `tests/test_order_lifecycle_fills__authoritative.py`,
`tests/test_checkpoint_and_seeds__authoritative.py`,
`reports/AUTHORITATIVE_ROI.md`, `data/roi/authoritative_roi_latest.json`,
this doc.

Modified (code): `db.py`, `settlement.py`, `resolution_settlement.py`,
`exits.py`, `pipeline.py`, `market_slate.py`, `cycle__sh9531e0ea.py`,
`maxexec_c57367ad.py`, `kalshi_client.py`, `simulation.py`, `reports.py`.
Modified (workflows): 53 files (shared lock ×52 + canonical checkpoint
step; 5 push-failure fixes overlap). Modified (tests): 7 fixture files
updated to confirmed-fill semantics. `scripts/regenerate_derived_artifacts.sh`,
`.gitignore`, `file_registry.json` (regenerated, 2,812 files).

## Tests run (actual results)

- Full suite: **1,986 tests collected; exit 0** (first run: 3 failures —
  2× file-registry staleness from this session's edits, 1× fixture
  seeding an unfilled live exit; registry regenerated, fixture corrected
  to confirmed-fill semantics; second run exit 0).
- New tests: 26 (19 fill-accounting incl. partial-fill pro-rata,
  duplicate-settlement attack, exit quantity/fees; 7 checkpoint/seed
  incl. cross-process hash-seed independence + MC convergence).
- `ruff check savehumanity/` clean. All 52 modified workflow files
  YAML-validated post-edit (59 writers total now share the lock);
  canonical workflow re-validated after the checkpoint edit. Four
  derived-artifact gates pass (`regenerate_derived_artifacts.sh --check`).
- Checkpoint CLI verified end-to-end against the real DB (create →
  verify incl. ledger chain → tamper detection → restore tests).

Data collected this session: **none** (read-only audits + derived
artifacts from the committed DB only; no network collection runs).

## Unresolved issues / blockers

1. **~30 non-canonical workflows still commit `data/savehumanity.db`
   without calling `regenerate_derived_artifacts.sh`** (pre-existing).
   The shared lock prevents races, but derived ROI artifacts can drift
   when they commit. Next: add the regenerate step to DB-writing
   workflows or stop them writing the canonical DB.
2. **`reports.py` realized aggregates** still include pre-fix locally
   booked `closed` rows (e.g. trade 2, +$0.66). Fix exists in
   `authoritative_roi` tiering; port the evidence join into
   `reports.py` next session (needs its pinned tests updated).
3. **`games.verified=0` everywhere** — verified-finals settlement is
   dead code until a source-trust verification policy exists.
4. **Entry bid/ask spread is not stored** — slippage beyond tick
   rounding is unmeasurable retroactively. Instrument forward.
5. **P5 collection**: real (non-seed) signal generation for
   NFL/NCAAF/NCAAM/NCAAW/weather/etc. — resolutions already exist;
   provenance-verified slates do not.
6. **P6 is sample-blocked**: 160 pending NBA signals must resolve
   before any gate/threshold conclusion. Do not tune at n=12.
7. `data/LEDGER.jsonl` (17 MB) vs `data/ledger_export.jsonl` divergence
   noted in earlier audits — canonical now exports each run; re-audit
   counts next session.

## Next-session checkpoint (start here)

1. `git status` clean on `arena/66fe8bc8-savehumanity` @ this commit;
   `/tmp/venv` may need recreation (system python has no pytest):
   `python3 -m venv /tmp/venv && /tmp/venv/bin/pip install -q pytest -r requirements.txt -r requirements-dev.txt`
2. Baseline: `/tmp/venv/bin/python -m pytest tests/ -q` → exit 0, 1,986 tests.
   `python -m savehumanity.authoritative_roi --check` → OK (fingerprint in report).
3. Then, in order: unresolved #2 (reports.py evidence join) →
   #1 (regenerate in DB-writing workflows) → #5 (non-seed slates for
   NFL/weather) → #3 (game verification policy) → #4 (spread stamping).
4. Never quote `ROI_RANKING.md` / `ROI_BOTTOM_LINE.md` / session-pack
   ROI numbers as headlines — `reports/AUTHORITATIVE_ROI.md` is the
   single system; actual vs counterfactual are never summed.
