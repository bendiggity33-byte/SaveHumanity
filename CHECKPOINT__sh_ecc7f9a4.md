# CHECKPOINT — arena/ecc7f9a4-savehumanity (sh_ecc7f9a4), 2026-12-29

Resume here. Demo/paper only. Read in order:
1. `SESSION_LOG__sh_ecc7f9a4.md` — what changed and why.
2. `ROI_AT_A_GLANCE.md` — the 4.0 front door (generated; do not hand-edit).
3. `README.md` — the top section ("ROI — read this first") and its pinned tests.

## Done this session
- ROI front door at the top of the repo: `ROI_AT_A_GLANCE.md` (generated) + README
  "read this first" section with tables (strategies, best signals, reproduce).
- Umbrella reproducer: `python -m savehumanity.roi_reproduce` runs the four packs
  (signal_roi, roi_rank snapshot, roi_rank__sh6cae3694 ladder, roi_glance) and
  exits non-zero on any drift. `scripts/reproduce_roi.sh` is the bash sugar.
- Stale `reports/ROI_ANALYSIS.md` + `data/roi_rankings__sh6cae3694.json`
  regenerated (hashes moved; numbers identical) — `--check` now passes.
- Broken link `reports/ROI_RANKING.md` (referenced by README + workflow,
  never committed) regenerated via `python -m savehumanity.roi_rank rank`.
- CI: `.github/workflows/roi-glance-check.yml` gates the front door on push/PR.
- Tests: `tests/test_roi_glance.py` (13 tests, 79 total ROI tests green).

## Next highest-value tasks
1. Run the scheduled resolution backfill (`scripts/h9b7e2d5c481__backfill_signal_resolutions.py`
   via `.github/workflows/h2f9a7c3d15__roi_ranking.yml`) — the resolved sample is the
   binding constraint (63 resolved / 160 pending). Regenerating the glance and README
   after it runs is the only required follow-up; the pin tests will flag it.
2. Regenerate `file_registry.json` (separate subsystem; needs the harness'
   `unique_names` machinery — not part of this front door).
3. Investigate the `reports/ROI_RANKING.md` vs `reports/ROI_ANALYSIS.md` overlap:
   they share no code; document the differences in the README front door further.
4. Fee verification (7% assumed) against the live Kalshi fee schedule — flagged
   in `LIMITATIONS_AND_FLAGGED_REVIEW.md`; do not size trades off this page until done.

## Verification
- `python -m savehumanity.roi_reproduce` → 4/4 PASS.
- `python -m pytest tests/test_roi_rank.py tests/test_roi_rank__sh6cae3694.py tests/test_roi_rank__sh214a4f89.py tests/test_roi_glance.py -q` → 79 passed.
- `python -m savehumanity.roi_glance --check` → GLANCE OK.
- `bash scripts/reproduce_roi.sh` → REPRODUCE OK.
