# Session sh_cdaa1c4d — ROI at the beginning of the repository (2026-12-29)

Ask ("Kalshi github 4.0"): turn the ROI analysis into something simple to
understand and reproduce, rank the best signals by ROI, and put easy, clear
tables at the beginning of the repository. Standing directive applied
autonomously; no frozen pre-registration, threshold, or staking rule changed.

## Audit (what was actually there)

Three parallel ROI packs existed and all headline numbers were already
reproducible — the problem was presentation and one stale pack:

| Pack | Engine | Status found |
|---|---|---|
| Canonical 1-contract | `savehumanity/signal_roi.py` → `reports/SIGNAL_ROI_RANKING.md`, `data/roi/` | `--verify` = REPRODUCTION MATCH (63 resolved, ROI −5.1%, p=0.654) |
| Flat-stake snapshot | `savehumanity/roi_rank.py` → `data/roi_dataset/` | `rank --check` OK (frozen 51-signal snapshot, −5.2%) |
| Ladder-stake replay | `savehumanity/roi_rank__sh6cae3694.py` → `reports/ROI_ANALYSIS.md` | **`--check` FAILED on arrival**: committed DB hashes no longer matched the published payload. Regeneration changed *only* DB/finals SHA-256 lines and the payload fingerprint — every ROI number identical (63 settled / 16 games). Refreshed artifacts committed with this session; `--check` now passes. |
| Recorded demo ledger | `reports/STRATEGY_LEADERBOARD.md` (2026-12-28) | Stale by design of its generator (2 settled trades then); left untouched, explained in the taxonomy table instead of hand-edited. |

README opened with a DEMO warning followed by chronological session logs — the
ROI answer sat ~90 lines down, inside session prose.

## Built

- **`savehumanity/roi_front_door.py`** — pure renderer from the canonical
  payload (+ optional ladder payload for the taxonomy table). Writes:
  - **`ROI.md`** (repo root): bottom line, 60-second glossary, book-in-one-row,
    strategies ranked by ROI, BET/REJECT filter, gates-passed ranking, price
    bands, category coverage (Weather/Crypto/Economics etc. honestly shown as
    `no signals`, not zero ROI), best-10 by ROI + largest dollar losses,
    single-gate diagnostics (passing-vs-failing ROI edge in pts; never-failed
    gates marked untested), a "why other ROI numbers differ" taxonomy (canonical
    −5.1% vs frozen-snapshot cross-check vs ladder +11.9% / stored-BET +27.7%
    vs recorded demo trades +40.5% n=5 — never blended), reproduce commands,
    the single next step from the payload, and a full audit trail.
  - **README block** between `ROI_FRONT_DOOR_START/END` markers, inserted after
    the DEMO warning and before the session logs; regeneration is idempotent.
  - `--check` verifies both artifacts against the payload *and* deep-recomputes
    the canonical DB fingerprints (`signal_roi.verify`), one command end-to-end.
- **`.github/workflows/roi-front-door.yml`** — tests + deep `--check` on any
  change to ROI.md/README/engine/payload.
- **`h2f9a7c3d15__roi_ranking.yml` patched** — the scheduled ranking bot now
  regenerates the front door and commits `ROI.md`/`README.md` with each ranking
  snapshot, so the tables cannot go stale when the payload refreshes.
- **`docs/ROI_IN_60_SECONDS.md`** — pointer to `ROI.md` as the front door;
  notes live counts there supersede dated prose counts.
- Regenerated `reports/ROI_ANALYSIS.md` + `data/roi_rankings__sh6cae3694.json`
  + `data/signal_roi_rankings__sh6cae3694.csv` (hash-only refresh, see above).

Canonical rule unchanged everywhere: 1 contract at the recorded price, held to
verified settlement (S1>S3>S2 frozen resolver), net of taker fee. Groups with
n<30 stay labelled `NO EVIDENCE`/`DIRECTIONAL` below ranked rows.

## Verification (all run this session)

```
python3 -m savehumanity.signal_roi --verify            → REPRODUCTION MATCH
python3 -m savehumanity.roi_rank rank --check          → check OK
python3 -m savehumanity.roi_rank__sh6cae3694 --check   → REPRODUCE OK (was FAILING)
python3 -m savehumanity.roi_front_door --check         → FRONT DOOR MATCH (deep)
python3 -m savehumanity.signal_roi --explain 106       → traces +228.4% row by hand
pytest tests/test_roi_front_door__sh_cdaa1c4d.py + all three ROI test files → pass
```

## Limits / next (unchanged by this session)

- Sample is still the constraint: 63 resolved / 160 pending / 128 synthetic.
  No strategy is promotable (best ranked strategy ROI −5.1%, p≈0.66, q≈0.95).
- Non-NBA categories have settled markets in the DB but zero scored signals;
  their ROI tables will appear automatically once pre-close signals exist.
- Next highest-value work remains the scheduled read-only resolution backfill
  (already automated) — do not tune gates/thresholds until resolved n doubles.
