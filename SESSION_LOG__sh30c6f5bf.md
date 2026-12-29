# Session arena/30c6f5bf-savehumanity — 2026-12-29 — Kalshi github 4.0: ROI made simple

**Ask:** turn the ROI analysis into something simple to understand, reproducible,
ranked by ROI, with clear tables at the beginning of the repository.

## Audit findings (what was actually wrong)

Three ROI systems existed and were individually correct but mutually confusing,
and two were stale:

1. `signal_roi.py` (canonical, 63 resolved, −5.1%) — reproduced (`REPRODUCTION
   MATCH`), but buried under chronological session logs in the README.
2. `roi_rank.py` snapshot — frozen at **51 settled / 297 rows**; README linked to
   `reports/ROI_RANKING.md`, which **did not exist** (broken link).
3. `roi_rank__sh6cae3694.py` (`reports/ROI_ANALYSIS.md`) — **REPRODUCE FAILED**:
   committed payload sha `4dca033f…` ≠ recomputed `373940f5…`; 2 tests failing.
   Cause: DB bytes drifted (ticks/ledger) after publication; every *number* was
   unchanged — regeneration diffed only timestamps/DB hashes.

## What was done

- **Regenerated all three systems** against the current DB
  (`66341689…`): canonical fingerprints unchanged (`935eb82c…` / `21c2dc8e…`),
  snapshot refreshed 297→351 rows / 51→63 settled (this also creates the
  previously-missing `reports/ROI_RANKING.md`), ladder analysis re-pinned.
  Cross-check now reads −5.2% on $31.70 (assumed fee) vs canonical −5.1% on
  $32.65 (published fee) — same 63 signals, fee treatment is the only gap.
- **New front door:** `savehumanity/roi_frontpage.py` renders
  `reports/ROI.md` (bottom line → reproduce commands → worked calculator
  example → headline → strategies → best signals → gates → BET/REJECT →
  price bands → calibration → category coverage → **reconciliation table**
  explaining −5.1% / −5.2% / +27.7% ladder / +11.9% ladder-all / +40.5%
  recorded n=5 / model-implied) and splices a condensed block into the top
  of `README.md` between `ROI-FRONT-PAGE` markers, before every session log.
  `--check` fails on drift *and* re-runs the canonical fingerprint verify.
- **Tests:** `tests/test_roi_rank__sh30c6f5bf.py` (10 tests) — independent
  hand recomputation of every CSV row and the totals, canonical↔cross-check
  agreement <0.2pp, README-block position, splice idempotence, drift detection.
- **CI:** new `.github/workflows/roi-frontpage__sh30c6f5bf.yml` runs all four
  reproductions + 76 ROI tests; the 6-hourly ranking workflow now regenerates
  the front page in the same commit so it cannot go stale silently.
- `scripts/reproduce_roi.sh` now reproduces **all four** ROI systems in one
  command. README's stale "51 signals" status paragraph updated;
  `SUPREME_MASTER_RESEARCH_LINKS.md` gained an ROI section with branch links.

## Independent spot-checks (no repo ROI code)

- Signal #106 by hand: $0.29 win, fee $0.0145 → +$0.6955 on $0.3045 = +228.4%. ✔
- DB query: `RISK_LIMITS` passed-set on the 63 resolved signals is *exactly*
  the 12 BET ids — so the "helpful gate" caveat on the front page is
  evidence-backed, not asserted. ✔

## Headline result (unchanged numbers, now readable in one minute)

63 resolved / 160 pending / 128 synthetic excluded · 31W/32L · −$1.65 on $32.65 ·
**ROI −5.1%, p=0.654, not significant**. Best ranked strategy is the only
rankable one and is negative; best signals are cheap longshot wins (+228% on a
$0.30 stake). Model beats market on calibration (Brier 0.207 vs 0.212) yet fees
leave the book negative. **Nothing is promotable; sample size is the constraint.**

## Verify

```bash
bash scripts/reproduce_roi.sh                                   # all four systems + tests
python3 -m savehumanity.roi_frontpage --check                   # front page only
python3 -m pytest tests/test_roi_rank__sh30c6f5bf.py -q         # 10 tests
```
