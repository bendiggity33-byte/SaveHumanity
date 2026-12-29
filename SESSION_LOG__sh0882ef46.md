# Session arena/0882ef46-savehumanity — "Kalshi github 4.0": ROI front door

**Ask:** turn the ROI analysis into something simple to understand, reproducible, with
best signals ranked by ROI, organised as easy tables at the beginning of the repository.
Standing directive applied autonomously; demo-only throughout, no orders, no credentials.

## What was actually wrong (found by running the existing checks, not by reading)

| # | Defect | Evidence |
|---|---|---|
| 1 | README front-linked `reports/ROI_RANKING.md` ("Start here for ROI") **did not exist** — never committed in any history | `git log --all -- reports/ROI_RANKING.md` empty; file missing on disk |
| 2 | `roi_rank` snapshot frozen at the older sample (51 resolved / 297 stored) while canonical `signal_roi` was at 63 / 351 — two "same answer" claims on different samples | `data/roi_dataset/snapshot_manifest.json` (2026-12-29T06:09, db `dd56cf12…`) vs `signal_roi_latest.json` |
| 3 | Ladder engine `roi_rank__sh6cae3694 --check` **failing**, 2 tests red | payload `4dca033f…` ≠ recomputed `373940f5…`; diff on regeneration = input hashes only, **zero numbers changed** (DB gained ticks, settled set unchanged) |
| 4 | Three headline ROIs (−5.1% / −5.2% / +11.9%) presented with no reconciliation; +11.9% is stake-weighted ladder arithmetic on the same 63 signals | ladder payload: 1-contract net −$1.65, ladder net +$7.34 |
| 5 | README opened with session logs; stale counts (63/114/120 of 297) in the newest session section | README head + arena/214a4f89 section |

## Decisions (autonomous, per standing directive)

1. **No fourth ROI engine.** New module `savehumanity/roi_dashboard__sh0882ef46.py` is a
   pure formatter over the three committed, already-verified payloads. It computes no ROI,
   opens no DB, and `--check` fails on any drift between payloads and published page.
2. **Refresh, don't rewrite, the two stale engines.** `roi_rank all` re-exported the snapshot
   from the live DB (read-only) → 63/160/128 of 351, creating the missing `ROI_RANKING.md`.
   `roi_rank__sh6cae3694` regenerated (hashes only). All three engines now describe the
   same sample; 1-contract nets agree to <0.4¢ (fee rounding): −$1.6524 / −$1.6491 / −$1.65.
3. **Front door = generated README section + standalone page**, between markers at the very
   top of `README.md` (after the demo warning, before all session logs) and
   `reports/ROI_AT_A_GLANCE.md`: KPI table, strategies/BET-vs-REJECT/gate-count/price-band
   ranked tables, per-gate diagnostics, category coverage (honest zeros beyond NBA),
   best/worst individual signals, the three-engine reconciliation table, reproduce commands.
4. **Snapshot staleness is labelled, not hidden and not fatal:** if the frozen snapshot falls
   behind the canonical resolved count, the page prints a ⚠️ banner and `--check` warns;
   a committed test fails as the reminder to re-run `roi_rank all`. (Limitation R12.)
5. **`scripts/reproduce_roi.sh` now runs all four verifies** (was ladder-only), and a new
   workflow `.github/workflows/roi-at-a-glance__sh0882ef46.yml` gates payload/report/README
   changes on all engines + all ROI suites.

## Headline result (unchanged, now simply presented)

63 resolved / 160 pending / 128 synthetic of 351 → **−$1.65 on $32.65, ROI −5.1%, p=0.654**.
No strategy is both n≥30 and significantly positive. Model still beats market on Brier
(0.2069 vs 0.2121); costs eat the edge. Best slices are directional hints only
(BET +34.1% n=12; `ev≥0.05` +41.6% n=17, p_bonf=1.0). Nothing promoted.

## Verification (all run this session)

- `signal_roi --verify` → REPRODUCTION MATCH (input `935eb82c…`, result `21c2dc8e…`)
- `roi_rank rank --check` → OK (after refresh; family 26, 0 ranked Bonferroni-significant)
- `roi_rank__sh6cae3694 --check` → OK (was FAILING; 0 numbers changed)
- `roi_dashboard --check` → MATCH; generation idempotent (README/page hashes stable on re-run)
- pytest: 3 pre-existing ROI suites (66 tests) green again + new dashboard suite (17 tests)
- `bash scripts/reproduce_roi.sh` → green end-to-end

## Files

New: `savehumanity/roi_dashboard__sh0882ef46.py`, `reports/ROI_AT_A_GLANCE.md`,
`reports/ROI_RANKING.md` (generated, previously missing),
`tests/test_roi_dashboard__sh0882ef46.py`,
`.github/workflows/roi-at-a-glance__sh0882ef46.yml`, this log, `CHECKPOINT__sh0882ef46.md`.
Refreshed: `data/roi_dataset/*`, `data/roi_rankings__sh6cae3694.json`, `reports/ROI_ANALYSIS.md`
(hashes only). Edited: `README.md` (front-door section + stale-count notes),
`scripts/reproduce_roi.sh`, `docs/ROI_IN_60_SECONDS.md` (pointer),
`LIMITATIONS_AND_FLAGGED_REVIEW.md` (R12), `PROJECT_BOARD.md` (session entry).
Untouched: frozen pre-registrations, canonical payload, SUPREME_MASTER_RESEARCH_LINKS (generated bulk).

Follow-ups flagged (R12): scheduled `roi_rank` snapshot refresh behind the 6-hour canonical
job; ladder payload whole-file-hash brittleness → row-fingerprint redesign under a new spec version.
