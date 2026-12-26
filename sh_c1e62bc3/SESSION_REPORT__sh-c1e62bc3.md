# Session report — arena/c1e62bc3-savehumanity (sh-c1e62bc3)

Claim: GitHub issue #118. Base: `c7f195a` (main). Scope: isolated
`sh_c1e62bc3/` + `tests/test_shc1e62bc3_injury_flow_ablation.py` +
`.github/workflows/sh-c1e62bc3_cycle__shc1e62bc3.yml`; canonical
`savehumanity/` used read-only; `file_registry.json` regenerated at
integration (deterministic, repo-relative paths — coordination note:
overlaps claim #106's stated registry scope; rebase-safe).

## What was verified before building
- Full canonical test suite on arrival: **1 pre-existing failure**
  (`test_file_registry_parses_is_relative_and_current`) — committed
  `file_registry.json` was stale vs the merged tree. Fixed here by
  regeneration after all new files landed.
- Canonical pipeline end-to-end (seed mode, isolated `--db` +
  `--artifact-root` so shared outputs untouched): 8 signals × 10 gate
  verdicts (80 rows), 18 ledger entries (chain verified in-run),
  5 pre-registrations, all 8 candidates REJECTED by design (synthetic
  provenance fails G-PROVENANCE hard gate). No demo order is placeable
  from seed data — correct behavior, not a bug.
- No `KALSHI_*` credentials in this sandbox (env absent; GitHub secrets
  API returns 403 for this token — documented in LIMITATIONS). Egress
  from the sandbox cannot reach Kalshi either. Auth check therefore
  runs first in the new Actions workflow and the cycle continues on
  auth failure (log-and-continue per directive).

## Built
1. **`injury_flow__shc1e62bc3.py`** — in-game injury impact simulation:
   paired (same-draw) healthy-vs-injured Monte Carlo over period flow,
   P(home leads after period q) trajectories, swing distribution
   (mean/P10/P50/P90 points cost), per-player attribution at the canonical
   85% replacement efficiency, and a per-period in-game exit hazard for a
   team's top available player (tail channel pre-game status cannot see).
   Reuses canonical `adjusted_player_minutes`/`estimator_b_expected_points`
   so it cannot drift from live Model B.
2. **`gate_ablation__shc1e62bc3.py`** — counterfactual gate value analysis
   over the logged control group (accepted AND rejected candidates):
   per-gate pass/fail would-have ROI, value + z, verdicts
   (`VALUE_POSITIVE` / `NO_MEASURED_VALUE` / `DESTROYING_EV` /
   `INSUFFICIENT_N`), accepted-vs-rejected ROI, corr(disagreement,|error|),
   corr(EV,outcome), and the n≥30 anti-overfitting guard. This implements
   SCIENTIFIC_METHOD.md's falsification test for the gate system itself.
3. **`run_cycle__shc1e62bc3.py`** — isolated end-to-end cycle: reads the
   canonical DB read-only, emits the TRADE ANALYSIS report (every
   candidate + reasoning, ablation table, ROI rankings with honest
   INSUFFICIENT_N cells, injury-flow table, ranked questions,
   limitations) and a dashboard JSON with projection/bet surfaces
   strictly separated. Read-only Kalshi auth probe included; never orders.
4. **Workflow** `sh-c1e62bc3_cycle__shc1e62bc3.yml`: auth-check FIRST
   (continue-on-error, logged), tests, cycle @6000 sims, artifacts upload.
5. **8 tests**, all passing, incl. DESTROYING_EV detection, the
   insufficient-N guard, paired-cost centring, hazard tail-widening,
   determinism, and a full seed-DB end-to-end.

## First real cycle output (seed DB, 2026-12-26)
Report: `artifacts/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh-9b66e75792f4dc62.md`
- 8 candidates, 0 settled ⇒ all ROI cells INSUFFICIENT_N (by design — no
  fabricated performance). Gate verdicts all INSUFFICIENT_N.
- Injury flow correctly nets the two seed injuries in AUR-EMP:
  home QUESTIONABLE star costs 1.11 pts, away OUT costs 3.56 pts →
  home win prob 0.561→0.646 (+8.4pp), lead-prob trajectory
  [0.52,0.54,0.55,0.56] → [0.56,0.59,0.62,0.65].
- Bug found & fixed during verification: an earlier trajectory definition
  (mean conditional win prob) is a flat martingale; replaced with
  P(leads after period q) and regression-tested.

## Cases/irregularities flagged for review
- See `LIMITATIONS__sh-c1e62bc3.md`. Headline: settled-trade n=0 in seed
  mode (live Actions cycle needed); hazard/replacement constants are
  assumptions awaiting OOS calibration; registry regeneration overlaps
  claim #106.
