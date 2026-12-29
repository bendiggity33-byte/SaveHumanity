# Session 2026-12-29 arena/62939d7f — ROI front page + reproducible gate

## What changed
1. **Reproduce gate fixed (false failure).** `roi_rank__sh6cae3694 --check` failed
   on every run because the payload hashed the *raw* live DB file, which changes every
   15-min collector cycle while no ROI number changed. The content fingerprint now
   excludes raw DB/finals file hashes and adds `input_sha256` (hash of consumed
   settled-signal rows, demo trades and counts). Markdown comparison normalizes hashes.
   Numbers were verified identical before/after (diff showed only hash/timestamp fields).
2. **Front page.** `savehumanity/roi_front_page.py` renders six tables from the committed
   payload into README.md between `<!-- ROI-FRONT:START/END -->` markers: four ROI
   definitions, strategies, gate count (+ 144-config grid), category, top BET signals,
   file index. Tables are never hand-typed. `--check` fails if README is stale.
3. Reproduce script and CI workflow now also run the front-page check.
4. Tests: `tests/test_roi_front_page.py` (4 tests). ROI rank tests pass (21 total).

## Reproduce
    python3 -m savehumanity.roi_rank__sh6cae3694          # recompute artifacts
    python3 -m savehumanity.roi_rank__sh6cae3694 --check  # gate
    python3 -m savehumanity.roi_front_page                # refresh README tables
    python3 -m pytest tests/test_roi_front_page.py tests/test_roi_rank__sh6cae3694.py -q

## Current result (payload e239178121acdaa2…)
- 63 settled signals / 16 games, NBA only. Stored-BET ladder: +$8.57 on $30.91 (+27.7%), n=12.
- 144 gate configs: 0 STABLE, 0 Bonferroni-significant. Nothing is promotable.

## Open / flagged
- Live DB keeps growing, so `--check` will report drift when new signals settle. That is
  the intended signal, but CI will need a frozen input snapshot to stay green between
  deliberate regenerations (not built yet — next step).
- Only NBA moneylines settled. NFL, NCAA, weather, crypto, politics, mentions: no settled
  outcomes yet; their ROI is not measured.
- Fee is ASSUMED (7%·p·(1−p)), not verified against the live schedule.
