# CHANGES — implemented improvements (audit trail)

Every entry states **what changed**, **why**, and **how it was verified**. This
is the append-only record the self-improvement loop writes to; dashboard
suggestions that are implemented get a line here.

## 2026-12-25 — initial build (session arena-8804f45e)

| # | Change | Why | Verification | Class |
|---|---|---|---|---|
| C-01 | Pure-Python RFC 8032 Ed25519 signer with `cryptography` fast path | sandbox has no `cryptography`; demo auth must still work | reproduces RFC 8032 §7.1 test vector exactly (`tests/test_signing.py`) | verified |
| C-02 | Demo-only URL guard in `config.assert_demo_url` | hard requirement: never touch real money | `tests/test_demo_guard.py` asserts non-demo URLs raise | verified |
| C-03 | Read-only auth check before any order | "first run a read-only authentication check" | `pipeline.execute` returns paper status when check fails; covered by `tests/test_pipeline.py` | verified |
| C-04 | Deterministic client order IDs + seen-set | prevent duplicate orders | `tests/test_duplicates.py` | verified |
| C-05 | Ten gates per event with per-gate reason/evidence | gate reasoning must be auditable | `tests/test_gates.py` (count, 75 % rule, side pricing) | verified |
| C-06 | 75 % gate threshold (8 of 10) as the trade permission | explicit requirement | `tests/test_gates.py` | verified |
| C-07 | Two independent estimators; disagreement promoted to headline | avoids single blended rating | `tests/test_simulation.py` (B ignores A inputs) | verified |
| C-08 | HCA pinned to measured home-win rate | removes a free parameter | `tests/test_simulation.py::test_hca_pinned` | verified |
| C-09 | 1-unit confidence sizing standardised to a 6 % reference edge | comparable ROI across strategies | `tests/test_simulation.py::test_units_reference` | verified |
| C-10 | Parlay prints naive product beside ρ-priced value | correlation risk must be visible | `tests/test_simulation.py::test_parlay_prints_both` | verified |
| C-11 | Pre-registration frozen before first bet; refuses overwrite | pre-registration requirement | `tests/test_ledger.py::test_prereg_idempotent` | verified |
| C-12 | Hash-chained ledger with head anchor + tamper detection | tamper-evident picks | `tests/test_ledger.py::test_tamper_detected` | verified |
| C-13 | Hash-named, Windows-safe artefact filenames | collision-proof, downloadable on Windows | `tests/test_naming.py` | verified |
| C-14 | Projection and bet surfaces split in dashboard | explicit requirement | `tests/test_dashboard.py` (section ids, no shared table) | verified |
| C-15 | Evidence-class separation (`demo_verified` / `paper_unverified` / `backtest_synthetic`) | prevents synthetic results being read as edge | `tests/test_analysis.py` | verified |
| C-16 | Jump detection ≥ $0.10 with news search links, marked unverified | no fabricated causation | `tests/test_tracking.py` | verified |
| C-17 | Injury archive with timestamp + sha256 and consecutive diffs | revision tracking requirement | `tests/test_injuries.py` | verified |
| C-18 | Provenance + freshness gates wired into G01/G02 | "rebuild only after freshness gates pass" | `tests/test_gates.py` | verified |
| C-19 | Stale reports pruned (one current artefact per report slug) | avoids contradictory duplicates | observed: `reports/` holds one of each | verified |
| C-20 | demo-only workflow with secrets never echoed | no credential leakage | `tests/test_no_secrets.py` scans the tree | verified |

## Open proposals (not implemented — tracked, not claimed)

| ID | Proposal | Blocking reason |
|---|---|---|
| S-01 | Retire strategies with negative ROI | needs n ≥ 30 settled live trades |
| S-02 | Re-specify the most-failed gate | needs an out-of-sample slate |
| S-04 | Closing-line weight sweep (0.3 / 0.5 / 0.7) | needs settled demo trades |
| S-05 | Per-player minutes redistribution after injuries | needs player-level box scores |
| S-06 | WebSocket ticker_v2 streaming | needs a runner with egress |
| S-07 | Order-book depth / slippage model | needs live demo depth snapshots |
