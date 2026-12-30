# Engineering report — session arena/454d39a0-savehumanity (2026-12-30)

Branch `arena/454d39a0-savehumanity` (base `bc189c9`). Scope: the SaveHumanity
priority directive, items 1–4 (accounting, ROI, automation, reproducibility).
Items 5–6 (data expansion, strategy gates) were not started; see §8.

Companion documents: `reports/ACCOUNTING_AUDIT__454d39a0.md` (evidence-classified
P&L per trade), `reports/ROI_AUTHORITY__454d39a0.md` (which ROI path is
authoritative and why).

---

## 1. Headline

* **Accounting defect confirmed and fixed in code.** The trade lifecycle counted
  requested contracts as held, settled unfilled orders at full size, and booked
  exit P&L from sells the exchange never showed filled. Fixed at the source
  (`order_lifecycle.py`, `exits.py`, `settlement.py`, `resolution_settlement.py`,
  writers). The committed database is **not rewritten**; historical rows are kept
  and labelled by evidence class.
* **Actual realized P&L on the committed DB is $0.00.** No trade has settled on a
  confirmed fill. The $5.95 of closed-trade P&L is unconfirmed and is excluded.
* **Root cause of the 12 REJECT-linked trades identified** from git history (§3.3).
  The BET-only and side guards were added 2026-12-30 05:33Z, after all 12 trades
  (last placed 02:17Z) were written.
* **Silent-failure paths in CI closed**: unit-test step made blocking, DB-continuity
  guard made blocking, `-X ours` removed from 16 pull steps (it silently discarded
  remote binary DB changes; verified in a scratch repo), concurrency group on 24
  writers, two pytest exit codes restored.
* **One authoritative ROI path chosen** (`signal_roi.py` for counterfactual,
  `accounting_audit.py` for actual). A demoted headline that mixed unconfirmed
  exit P&L into "actual demo ROI" was fixed.
* **Simulation determinism verified** across processes with different hash seeds.

**Not resolved:** the exchange-vs-DB reconciliation gap (100 demo orders vs 19
ledger entries; 228 positions vs 27 open trades). It cannot be closed from this
sandbox (no Kalshi egress). See §6.

---

## 2. Files

**Inspected (read-only):** `REPO_MAP.md`, `Makefile`, `pytest.ini`, `pyproject.toml`,
all of `.github/workflows/` (88 files, audited by pattern and by YAML parse),
`savehumanity/{ledger,settlement,resolution_settlement,exits,pipeline,db,
kalshi_client,cycle__sh9531e0ea,market_slate,maxexec_c57367ad,signal_roi,
roi_rank,roi_rank__sh6cae3694,simulation,kalshi_fees__sh22b68fa5}.py`,
`scripts/h1d5c3e8a96__db_continuity.py`, `data/savehumanity.db` (read-only, `mode=ro`),
`data/savehumanity.sqlite3`, `data/auth_checks/reconcile_latest.json`,
`data/reconcile_demo__sh6e70c39b.json`, `data/sh_05e83428/live_snapshot_20261228.json`,
`data/roi/signal_roi_latest.json`, the ROI and settlement reports under `reports/`,
and the existing test files named in §5. Git history was fetched in full
(`git fetch --unshallow`, read-only) to trace the REJECT-linked trades.

**Changed:**

| area | files |
|---|---|
| lifecycle (new) | `savehumanity/order_lifecycle.py`, `savehumanity/accounting_audit.py` |
| schema, client | `savehumanity/db.py` (SCHEMA_VERSION 2, 12 trade columns, `order_events`, 2 unique indexes), `savehumanity/kalshi_client.py` (`get_order`, paged `get_orders`) |
| accounting | `savehumanity/exits.py`, `savehumanity/settlement.py`, `savehumanity/resolution_settlement.py` |
| writers | `savehumanity/pipeline.py`, `savehumanity/market_slate.py`, `savehumanity/cycle__sh9531e0ea.py` |
| ROI | `savehumanity/roi_rank__sh6cae3694.py` (actual headline uses confirmed evidence only), regenerated `reports/ROI_ANALYSIS.md`, `data/roi_rankings__sh6cae3694.json` |
| workflows (34 files) | 24 concurrency blocks; 16 pull steps without `-X ours` plus `merge.ours.driver`; unit-test and continuity guard made blocking; 2 pipe-masking pytest steps fixed |
| tests | updated (deliberately, see §5): `test_open_position_statuses__sh685652bf.py`, `test_exits_tiers_official_ingest__sh3210d634.py`, `test_sh05e83428_canonical_and_research.py`, `test_defects_108_111__sh0b44cda2.py`, `test_multileague_resolution_weather__sh4b843912.py`, `test_resolution_ingest__sh5b82e809.py`, `test_canonical__sh98297a21.py`, `test_slate_v2_exits_reports__sh20e0bddf.py` (unchanged, passes) |
| new tests | `tests/test_fill_lifecycle__454d39a0.py` (22 tests), `tests/test_roi_actual_vs_unconfirmed__454d39a0.py` (2), `tests/test_reproducibility__454d39a0.py` (2) |
| registry | `file_registry.json` regenerated with `savehumanity.ids.write_registry` |

**Not touched:** `data/savehumanity.db` (committed, byte-identical), any credential
file, `credentials__59406df1.py`, frozen packs (`src/`, `sh_*/`, `arena_*/`,
`savehumanity_*/`, `strategies*/`, `research/`, `sessions/`, `registry/`, `tools/`,
`scripts/` except read-only reference). Resolution settlement stays default-OFF
(`Config.settle_from_kalshi_resolutions = False`). Demo-only restrictions are unchanged.

---

## 3. Findings and bugs fixed

### 3.1 Accounting (directive item 1)

| # | defect (before) | fix | regression tests |
|---|---|---|---|
| A1 | `OPEN_TRADE_STATUSES` treated every working status as held for **settlement** (settlement used requested contracts). | Exposure still counts working orders (reserved capital is real). Settlement, exits and P&L use `confirmed_fill()`, which is 0 for resting/accepted/unfilled. | `test_open_position_statuses__sh685652bf.py` (rewritten, documented), `test_fill_lifecycle__454d39a0.py::test_settlement_settles_only_confirmed_quantity` |
| A2 | `exits.apply_exit` closed the position and booked `(exit−entry)×requested` immediately. Five closed trades (ids 1, 2, 11, 21, 24; +$5.95) had no fill check. | Live exits **submit** a sell (`exit_pending`, still held). P&L is booked only after `confirm_exit_fills` sees a terminal sell with a fill and a reported fill price. A zero-fill cancel returns the position to held; a partial fill books the sold part only. | `test_open_position_statuses…::test_filled_position_exit_books_pnl_only_after_sell_fill_is_confirmed`, `test_fill_lifecycle…::test_zero_fill_exit_cancel…`, `…::test_exit_fill_without_reported_price…`, `…::test_partial_exit…`, `…::test_evaluate_open_exits_books_a_confirmed_sell_fill` |
| A3 | `refresh_open_order_statuses` promoted `resting→executed` on status alone; a zero-fill cancel was recorded with `pnl=0.0` (a realized value for an order that never executed). | Every snapshot goes through `order_lifecycle.apply_snapshot`: fill quantity comes from the exchange fill field, promotion needs confirmed fill > 0, zero-fill cancel stores `pnl_usd = NULL`. Idempotent; terminal trades are never modified. | `test_fill_lifecycle…::test_snapshot_promotes_only_on_confirmed_fill…`, `…::test_zero_fill_cancel_records_unfilled…`, `…::test_terminal_trades_are_never_modified…` |
| A4 | `settle_from_resolutions` and the weather branch of `reconcile_resolved_markets` settled full requested size. A resolved ticker with an unfilled order settled. | Both use confirmed quantity; a `resting` order is `SKIP_UNFILLED`. | `test_resolution_ingest…` (fixtures corrected), `test_multileague…::test_resting_order_is_not_settled_by_resolution`, `test_defects_108_111…::test_resting_unfilled_live_row_never_settles` |
| A5 | A position with a working exit sell could also be paid out at expiry (double count). | `confirmed_fill()` is 0 while `exit_pending`; expiry settlement skips it until the sell resolves. | `test_fill_lifecycle…::test_exit_pending_contracts_are_never_settled_at_expiry` |
| A6 | `pipeline._emit_signal` and `market_slate` stored requested contracts with no fill state. The schema had no fill column. | Placement response is stamped with `stamp_live_placement` (state; fills only when the exchange reports them; `executed` without a fill field is a full fill, labelled inferred). | `test_fill_lifecycle…::test_stamp_live_placement_never_invents_a_fill` |
| A7 | Duplicate exchange orders and duplicate settlements were not blocked by the schema. | Unique partial indexes on `trades.kalshi_order_id` and `settlements.trade_id`. Applied only after confirming **0 duplicates** in the committed DB. | `test_fill_lifecycle…::test_duplicate_exchange_order_id…`, `…::test_duplicate_settlement…` |
| A8 | No audit trail for state changes. | `order_events` table, one row per transition; ledger entries `order_transition`, `exit_submitted`, `exit_fill`, `exit_unfilled`. | `test_fill_lifecycle…::test_snapshot_promotes…` (event count asserted) |
| A9 | Writers did not re-check the signal decision at send time. | `assert_bet_signal()` reads the stored signal row before any order (pipeline, cycle writer, slate). A REJECT or missing signal raises and no order is sent. | `test_fill_lifecycle…::test_only_stored_bet_signals_may_be_ordered` |
| A10 | Cancel without a fill field could erase or invent a fill. | Kept as stored (`cancel_fill_unreported_stored_kept`). Never assumed filled, never erased. | `test_fill_lifecycle…::test_cancel_without_fill_field_keeps_stored_fill` |

**Migration.** The schema change is additive (12 nullable columns, one table,
two unique indexes). Verified on a copy of the committed DB: `PRAGMA
integrity_check = ok`, row counts identical across all 27 tables, and 0 duplicate
keys, so the indexes apply. Legacy rows keep NULL fill columns and are classified
by `fill_basis`:

* `legacy_exchange_status_executed` — status `executed` with an order id (full fill, inferred);
* `synthetic_mock_full_fill` — `mock_kalshi_demo` rows, labelled synthetic;
* `unconfirmed` — everything else (0 contracts).

The committed DB will migrate on the next pipeline run. This is the only data
change, and it is additive.

### 3.2 ROI (directive item 2)

| # | defect | fix |
|---|---|---|
| R1 | `roi_rank__sh6cae3694` headlined "actual demo" ROI from closed-trade P&L that included 5 unconfirmed exits. | Actual headline uses only confirmed evidence. Unconfirmed P&L is reported on its own line. Regenerated artifacts. |
| R2 | Three ROI implementations gave different figures with no stated authority. | Authority decision in `reports/ROI_AUTHORITY__454d39a0.md`. |
| R3 | `db_path` in ROI artifacts assumed the DB sits inside the repo (broke on temp DBs). | `_display_path` helper. The regenerated payload hash changed (`769524af…` → `8dbf9962…`) because of R1, not because of R3; R3's effect on the hash was not isolated. |

Current figures (none mixed, see the authority report): actual realized **$0.00**;
unconfirmed excluded **$5.95 / 5 trades**; counterfactual signal ROI **−5.1%** on
63 resolved signals (−$1.65 on $32.65, p = 0.654); 128 synthetic excluded.

### 3.3 Origin of the REJECT-linked trades (open item from the previous session)

This is now traced, not inferred:

* `savehumanity/cycle__sh9531e0ea.py` was created in commit `2704c84d`
  (2026-12-28 06:32Z). At that commit the only order gate was
  `dec["decision"] == "BET" and not dup`, where `dec` is **recomputed** from the
  candidate row by `evaluate_candidate`, not read from the stored
  `signals.decision`. No side check existed.
* The BET-only guard (`signal_decision != "BET"`) and side-flip guard (`side_ok`)
  were added in commit `284b19fc` (2026-12-30 05:33Z). The commit message cites
  "#377: 5 of 7 REJECT-linked trades were flipped".
* All 12 REJECT-linked trades (ids 18, 20–24, 27–32) were placed between
  2026-12-28 08:06Z and 2026-12-30 02:17Z, i.e. before the guards existed.
* Seven of them (18, 20, 21, 23, 27, 30, 32) have **side opposite to their linked
  signal** (trade `no`, signal `yes`), consistent with the pre-guard side-flip
  path. The other five match on ticker and side but are REJECT at the stored row.
* The current code cannot produce these rows: it reads the stored decision and
  refuses side flips. A regression test pins the BET-only check.

### 3.4 Other code-level findings (not fixed here)

* **`maxexec_c57367ad.py` (canonical package) is a second order path.** It places
  orders for its own gate's `TRADE` decisions and does not read the DB signal
  decision. At `maxexec_c57367ad.py:287-289` it calls
  `client.place_order(..., price_dollars=float(price), ...)`. `place_order`
  (`kalshi_client.py:409`) has no `price_dollars` parameter (it takes
  `yes_price_dollars` / `yes_price_cents`), so the live call raises `TypeError`,
  which the code catches and records as `DEMO_ORDER_FAILED_PAPER_FALLBACK`.
  Demo orders from this path are therefore not placed today. **Deliberately not
  fixed here:** correcting the keyword would enable an order path that skips the
  DB BET gate. Route it through the gate first. It is invoked by
  `sh_c57367ad_daily_cycle.yml` (not verified against that workflow's schedule).
* `roi_rank.py` and `roi_rank__sh6cae3694.py` still use an assumed fee model.
  Demoted, not removed.

### 3.5 CI and automation (directive item 3)

| # | finding | change |
|---|---|---|
| W1 | `-X ours` on `git pull` in 16 workflows. Verified in a scratch repo: with the binary DB changed on both sides, `-X ours` exits 0, **keeps the local DB and silently drops the remote writer's changes**, even with a `-merge` attribute. A plain pull exits 1 with a conflict. | Replaced by `git config merge.ours.driver true && git pull --no-rebase --no-edit origin …` with an explicit failure. The documented `merge.ours.driver` keeps JSON/MD/HTML generated-file merges as intended (`.gitattributes`); the binary DB now fails loudly instead of being overwritten. |
| W2 | Unit-test step in `h4f5a488e23a__daily_pipeline.yml` was `continue-on-error: true`. | Blocking. |
| W3 | DB-continuity guard in `h2f9a7c3d15__roi_ranking.yml` was non-blocking. It detects append-only table shrink, which is the data-loss event. | Blocking. |
| W4 | 24 workflows that commit writes had no concurrency group. | Added the existing `savehumanity-write` group with `cancel-in-progress: false` (queue, never kill mid-commit). |
| W5 | `pytest | tail` in `canonical-cycle__sh98297a21` and `sh-38396c98` hid pytest's exit status (GitHub's default shell has no pipefail). | Pipe removed. Eight workflows already set `pipefail` (e.g. `pipeline.yml`). |

All 88 workflow files parse as YAML (PyYAML, `yaml.safe_load`).

**Not verified on GitHub Actions.** These workflows run only on GitHub. Changes
W1–W5 are verified by YAML parsing and by the local git experiment, not by a run.
The first scheduled run after merge is the real test.

### 3.6 Reproducibility (directive item 4, partial)

* `simulation.simulate_game` is deterministic for identical inputs across two
  separate interpreters with different `PYTHONHASHSEED` values (byte-identical
  JSON). The seed is actually used (a different seed changes the output).
  `tests/test_reproducibility__454d39a0.py`.
* Pipeline seed smoke (`make seed-smoke` equivalent) and mock mode both run to
  completion on a temp DB with no errors. Neither produced a BET on this data,
  so the order path is covered by unit tests, not by an end-to-end run.
* **Not done:** calibration against Kalshi market-implied probabilities as a
  standing test, look-ahead audit of the full feature pipeline, Monte Carlo
  convergence tests.

---

## 4. Reconciliation gaps (not resolved)

| measure | exchange (2026-12-30 06:38Z) | ledger / DB | note |
|---|---|---|---|
| demo orders | 100 | 19 `demo_order` ledger entries | the reconcile output holds counts only, not per-order detail |
| held positions | 228 | 27 open trades | 2026-12-28 snapshot already showed 102 held positions (all nonzero) |
| incident #182 | 4 executed canonical orders absent from DB | — | listed in `reports/INCIDENT_182_RECONCILIATION__sh6e70c39b.md` |

**Working hypothesis (not verified):** the demo account is shared. 16 non-test
files call `place_order` (5 in the canonical package, the rest in frozen packs) (`grep -rl "\.place_order("`), including
frozen packs and `maxexec_c57367ad`. Orders from those paths would appear on the
exchange but not in this DB. The reconcile already separates `sh-` client order
ids (`unrecorded_sh_orders`), but no per-order dump exists to attribute the rest.

**Why it is not closed:** the sandbox can reach only GitHub, PyPI and npm.
Kalshi is not reachable. A read-only, per-order reconciliation (`GET` only) must
run in a workflow with the existing demo credentials. The reconcile script
already does this and should emit per-order rows with `client_order_id` prefix,
`fill_count_fp`, and ticker.

---

## 5. Tests

### 5.1 Existing tests changed (deliberate; each documented in its file)

The directive asks that critical tests be blocking and that changed expectations
be deliberate. These tests asserted the defect itself:

* `test_open_position_statuses__sh685652bf.py` — the 2025-12-25 test that let an
  `accepted` order settle at full size. Its header now records the semantic
  change. Exposure assertions are kept. Settlement and exit assertions now
  require a confirmed fill.
* Fixtures that modelled a held position as `resting` (zero fills) were changed to
  `executed` with an order id: `test_exits_tiers_official_ingest__sh3210d634.py`,
  `test_sh05e83428_canonical_and_research.py`, `test_defects_108_111…`,
  `test_multileague…`, `test_resolution_ingest…`, `test_canonical__sh98297a21.py`.
  Each change has an inline comment.
* Expected values that claimed realized P&L for unexecuted orders (`pnl_usd = 0.0`
  on a zero-fill cancel) are now `NULL`.
* Live-exit expectations (`EXIT` closes immediately) are now `EXIT_SUBMITTED` plus
  a fill-confirmed close.
* Two fixtures reused one order id; the unique index correctly rejects that. Ids
  were made distinct.

No assertion was weakened to make a test pass; each changed one encodes the new
rule and is named for it.

### 5.2 Commands and actual results (final state of this branch)

| command | result |
|---|---|
| `/tmp/venv/bin/ruff check savehumanity/` | **All checks passed** |
| `pytest tests/ -q --junitxml=…` (full suite, `/tmp/venv`, Python 3.11.2, pinned requirements) | **exit 0**; 1994 collected; **0 failed, 0 errors**; 1 skipped/xfail (the documented `test_sh5d9766f0` xfail: an empirical regularity, not a contract). Baseline before this session: exit 0 |
| new/changed focused files (`test_fill_lifecycle__454d39a0`, `test_roi_actual_vs_unconfirmed__454d39a0`, `test_reproducibility__454d39a0`, `test_roi_rank__sh6cae3694`, `test_open_position_statuses…`, `test_exits_tiers…`, `test_sh05e83428…`, `test_multileague…`, `test_resolution_ingest…`, `test_defects_108_111…`, `test_canonical__sh98297a21`) | all pass |
| `python -m savehumanity.pipeline --mode seed --db /tmp/…` (CI seed smoke) | exit 0; signals 8, bets 0, errors [] (matches CI assertion) |
| `python -m savehumanity.pipeline --mode mock --db /tmp/…` | exit 0; signals 8, bets 0, errors [] (no BET on this data, so order path not exercised end-to-end) |
| migration on a **copy** of `data/savehumanity.db` | `integrity_check = ok`; 27 tables, 0 row-count differences; 12 columns added |
| YAML parse of all `.github/workflows/*.yml` | 0 errors |
| `test_roi_rank__sh6cae3694` (committed artifacts vs recompute, `--check`) | passes; the suite regenerated `reports/ROI_ANALYSIS.md` at 06:58Z (see §9) |
| `python -m savehumanity.accounting_audit --db data/savehumanity.db` (read-only; DB sha256 unchanged) | 32 trades; actual $0.00; unconfirmed $5.95 (5); unfilled requested contracts not held 52; resolved-but-open 8; duplicate order ids 0; duplicate settlements 0; trades not linked to a BET signal 12 |

### 5.3 Coverage added (new tests)

* `test_fill_lifecycle__454d39a0.py` — 22 tests: fixed-point parsing; unknown-stays-unknown; classify matrix (6 cases); resting has no confirmed fill; legacy and synthetic basis labels; status mapping; snapshot promotion and idempotence; zero-fill cancel; cancel without fill field; terminal immutability; placement stamping; BET guard (3 cases); duplicate-order and duplicate-settlement schema guards; `order_events` existence; partial settlement quantity; zero-fill and unpriced exit; partial exit; exit_pending never settled at expiry; evaluate wiring of the poll.
* `test_roi_actual_vs_unconfirmed__454d39a0.py` — 2 tests on a temp DB: unconfirmed exit excluded; confirmed exit included.
* `test_reproducibility__454d39a0.py` — 2 tests: cross-process identical output; seed sensitivity.

---

## 6. Unresolved issues (blockers and open items)

1. **Exchange vs DB reconciliation (§4).** Cannot be run from this sandbox. Needs
   a workflow with demo credentials and a per-order read.
2. **`maxexec_c57367ad.py` order path (§3.4).** Bypasses the DB BET gate and
   fails today only because of a keyword mismatch. Must be routed through the
   canonical gate or disabled before anyone fixes the keyword.
3. **Historical P&L rows.** Five `UNCONFIRMED_EXIT_PNL` rows (trades 1, 2, 11, 21, 24) remain in the DB,
   labelled in the audit and excluded from actual. They are not corrected, because
   the true fills are unknown. A reconcile against exchange fills is needed to
   restate them.
4. **Trades 3–10 (8 trades) have a `market_resolutions` row but are still
   `executed`.** Settlement will apply them once the policy flag or an official
   final covers them. The flag (`config.py:134`) defaults to `False` and is not
   changed here.
5. **Incident #182 orders** (4 executed canonical orders absent from DB) are
   unchanged.
6. **Workflow changes are untested on GitHub** (§3.5).
7. **`reconcile_demo_orders` still writes nothing back.** It reports only. Writing
   fill-confirmed status back is a follow-up.
8. **Historical exits have no exit order id on record.** The committed DB
   predates the `exit_kalshi_order_id` column, so none of the 5 closed trades can
   be matched to an exchange sell. They are classified UNCONFIRMED.
9. **Entry fees.** The entry placement does not record a fee. `trades.fees_usd`
   exists, but I did not exhaustively trace which writers populate it. Realized
   exit P&L subtracts exit fees only. This is a documented limitation of
   `_book_exit_fill`, not verified across all paths.
10. **Partial-fill exits** keep the position in `exit_pending` until the sell is
    terminal (conservative). Exposure remains full during that window.

---

## 7. Changelog (this session)

* `order_lifecycle.py` — new: normalized order states, fill basis labels,
  `confirmed_fill`, `apply_snapshot`, `stamp_live_placement`, `assert_bet_signal`,
  `order_events` logging.
* `accounting_audit.py` — new: read-only evidence classification of every trade.
* `db.py` — SCHEMA_VERSION 2; 12 trade columns; `order_events`; unique indexes on
  `trades.kalshi_order_id` and `settlements.trade_id`; `exit_pending` open status.
* `kalshi_client.py` — `get_order(order_id)` (read-only); `get_orders` takes
  `cursor` and `limit`.
* `exits.py` — fill-confirmed exit flow (`apply_exit` submits; `confirm_exit_fills`
  books; `_book_exit_fill`); `refresh_open_order_statuses` uses snapshots; list
  fallback for list-only clients; poll wired into `evaluate_open_exits`.
* `settlement.py`, `resolution_settlement.py` — confirmed quantity only; counterfactual
  P&L kept as a labelled field, not the realized value.
* `pipeline.py`, `market_slate.py`, `cycle__sh9531e0ea.py` — stamp placement; BET
  guard reads the DB at send time.
* `roi_rank__sh6cae3694.py` — evidence-class filter for the actual headline; path
  helper; artifacts regenerated.
* 34 workflow files (see §3.5).
* `file_registry.json` regenerated.
* Tests: §5.

---

## 8. Not done (directive items 5–6) and next steps

**Not started:** data expansion (item 5) and strategy/validation-gate research (item 6).

Data status (item 5, from the committed DB and existing artifacts only):
* Real resolved signals: 63, all NBA. `signal_roi`'s `category_coverage` reports
  0 resolved for every other category. NFL and NCAA MBB have excluded rows only.
  Economics, NCAA WBB, NCAA FB, Crypto, Weather, NHL and others have no signals.
* The 128 seed signals are synthetic (`SEED_SYNTHETIC`, strategies 001/002, all
  REJECT). They are excluded from every figure and must stay excluded.
* **Blocker:** the sandbox can reach only GitHub, PyPI and npm. External sources
  (NBA, NFL, NCAA, weather, economics, elections, crypto) cannot be fetched here.
  No historical data was collected in this session.

Next steps, in priority order:
1. Route or disable `maxexec_c57367ad.py`'s order path (§6.2).
2. Run a per-order, read-only demo reconciliation in CI and attribute non-`sh-`
   orders (§4). Restate the 5 unconfirmed P&L rows against fills.
3. Let the migration run on the next pipeline run, then verify the new columns
   populate on live placements and that `order_events` rows appear.
4. Confirm the workflow changes on the next scheduled runs. In particular, verify
   a deliberate DB conflict fails loudly and does not overwrite.
5. Settle the historical trades 5–10 under an explicit owner policy decision on
   the resolution-settlement flag (not changed here).
6. Strategy gates (item 6): sweep 1–10 gates with out-of-sample, execution-adjusted
   ROI, and keep losing strategies in the record.
7. Calibration and Monte Carlo convergence tests against Kalshi market-implied
   probabilities (item 4, remainder); look-ahead audit of the feature pipeline.

---

## 9. Checkpoints and reproducibility

* Branch: `arena/454d39a0-savehumanity`. Commit and push to `origin` on this branch
  only. No merge or PR was made in this session.
* **The test suite rewrites tracked artifacts** (`reports/ROI_ANALYSIS.md`,
  `data/roi_rankings__sh6cae3694.json`) as a side effect. The rewrite is
  deterministic and reflects the current DB, but review those diffs.
* Reproduce: `/tmp/venv/bin/python -m pytest tests/ -q`;
  `/tmp/venv/bin/python -m savehumanity.accounting_audit --db data/savehumanity.db --md reports/ACCOUNTING_AUDIT__454d39a0.md`;
  `/tmp/venv/bin/python -m savehumanity.roi_rank__sh6cae3694` (regenerates ROI artifacts).
