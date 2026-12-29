# Checkpoint — arena/0882ef46-savehumanity (2026-12-29)

State at session end; next session resumes from here without redoing work.

**Done**
- All 3 ROI engines on the same 63-signal sample; all `--check`/`--verify` green.
- Front door live: ROI tables at top of `README.md` (marked generated section) +
  `reports/ROI_AT_A_GLANCE.md`; missing `reports/ROI_RANKING.md` created by snapshot refresh.
- `bash scripts/reproduce_roi.sh` runs all 4 verifies + 4 ROI test suites.
- New CI: `.github/workflows/roi-at-a-glance__sh0882ef46.yml`.

**Canonical numbers (1 contract, net of taker fee)**
63 resolved / 160 pending / 128 synthetic of 351 · −$1.65 / $32.65 · ROI −5.1% · p=0.654 ·
31W/32L · Brier model 0.2069 vs market 0.2121. Nothing significant, nothing promoted.

**Verify in <60s**
```bash
bash scripts/reproduce_roi.sh
python3 -m savehumanity.roi_dashboard__sh0882ef46 --check
```

**Open / next**
1. Snapshot will go stale again when the 6h canonical job resolves more signals —
   dashboard banner + test will flag it; re-run `python3 -m savehumanity.roi_rank all`
   and regenerate dashboard + ladder artifacts in the same change (R12).
2. Ladder `--check` breaks on any DB tick append (whole-file hash in payload);
   row-fingerprint redesign needs a new spec version, not a silent edit (R12).
3. Sample is the constraint: do not tune thresholds until resolved n ≥ ~2× (126+).
4. Non-NBA categories still have 0 modelled signals — coverage table shows the zeros.
