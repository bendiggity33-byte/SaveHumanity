# Session log — Kalshi GitHub 4.0: ROI at a glance (branch arena/e4287e58-savehumanity)

Base commit: `6c567ea` (main). Date: 2026-12-29 (UTC).

## Done this session

1. **Tables at the top of the repo.** `savehumanity/roi_glance__kalshi4.py` renders a
   "ROI at a glance" block (book, strategies by ROI, top-10 signals by ROI, gate-count ROI,
   entry-price ROI, category/decision ROI, next step, reproduce commands) straight from
   `data/roi/signal_roi_latest.json`. The block is spliced under the README title and
   written to `reports/ROI_AT_A_GLANCE.md`. Nothing is typed by hand, so it cannot drift
   silently: `python3 -m savehumanity.roi_glance__kalshi4 --check` fails on a stale README.
2. **Tests.** `tests/test_roi_glance__kalshi4.py` (13 tests): committed README matches payload,
   block is the first section after the title, pipes escaped, no `None`/`nan` leaks, splice is
   idempotent, stale README is detected.
3. **Repaired two failing tests** in the legacy ranking (`roi_rank__sh6cae3694`). The tracked
   DB is rewritten by live collectors, so its committed artifact had drifted. Regenerated
   `data/roi_rankings__sh6cae3694.json` and `reports/ROI_ANALYSIS.md` with the module's own
   command.
4. **Registry.** `file_registry.json` rebuilt with `savehumanity.ids.write_registry` (2608 files,
   0 collisions) so the integrity test passes.

## Verified (commands run in this session)

- `python3 -m savehumanity.signal_roi --verify` → REPRODUCTION MATCH (input + result fingerprints match).
- `python3 -m savehumanity.roi_rank__sh6cae3694 --check` → OK after regeneration.
- Full suite (`python -m pytest tests`): **1783 passed, 1 skipped, 4 xfailed, 5 xpassed**.
- Scheduled workflow `h2f9a7c3d15__roi_ranking.yml` now refreshes the README block
  (`--write`), verifies it (`--check`) and commits README + glance report with the ranking.

## Current numbers (from the payload, not re-typed)

63 resolved, 160 pending, 128 synthetic excluded. Net −$1.65 on $32.65 staked, ROI −5.1%,
p = 0.654. Model Brier 0.2069 vs market 0.2121 (gap not significance-tested).
No strategy is significant after FDR correction.

## FLAGGED FOR REVIEW

- **Kalshi demo API is not reachable from this sandbox** (`demo-api.kalshi.co` returns HTTP 000;
  the outbound allowlist is GitHub, npm and PyPI only). So the resolution backfill, the demo order
  path and the read-only auth check cannot run here. They run in GitHub Actions
  (`h2f9a7c3d15__roi_ranking.yml`). Nothing in this session placed or simulated an order.
- **Sample size is the binding constraint.** 63 resolved signals cannot rank strategies at the
  30-signal threshold beyond the one strategy already shown. Thresholds should not be tuned
  until resolved n roughly doubles (as the existing recommendation says).
- **Two ROI rankings coexist:** `signal_roi` (`reports/SIGNAL_ROI_RANKING.md`, the canonical one
  shown at the top of the README) and the legacy `roi_rank__sh6cae3694` (`reports/ROI_ANALYSIS.md`,
  a cross-check). They agree within fee treatment (−5.1% vs −5.2%). The legacy artifact will
  drift again whenever the tracked DB changes; `--check` will then fail until it is regenerated.
- **Best-signal table is biased toward cheap winners** (one trade each). It is labelled as
  examples, not evidence.
- **Categories:** only NBA has scored signals. NFL has 16 signals, all excluded. Weather, politics,
  mentions, crypto and the others have no scored signals in this DB yet. These categories are
  not ranked and must not be read as "unprofitable".
- **Not done in this session:** the full multi-category data expansion, new validation-gate
  configurations, and new strategy simulations. Those need live data access and more sample.
  They are the next items on the project board.

## Next checkpoint

1. Let the scheduled backfill grow resolved n (GitHub Actions only).
2. Regenerate `reports/ROI_AT_A_GLANCE.md` and README via `--write` after each payload refresh.
3. Confirm `--check` and `--verify` pass on `main` after the merge.
