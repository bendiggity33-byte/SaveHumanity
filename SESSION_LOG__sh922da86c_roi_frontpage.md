# SESSION LOG — arena/922da86c-savehumanity (2026-12-29) — ROI front page & repository organization

**Branch:** `arena/922da86c-savehumanity` (from `5b5a086`) · **Scope:** "Kalshi github 4.0" — make the ROI
analysis simple to understand, reproducible, and ranked by ROI; organize it and put easy, clear-to-read
tables at the **beginning of the repository**.

## What was delivered

1. **`README.md` → new top section "ROI AT A GLANCE — the whole analysis on one screen"** (inserted
   immediately after the demo-only notice, before all session history):
   - **R1** one-row answer: 63 resolved · 31/32 W/L · 49.2% win · −$1.65 net on $32.65 · **ROI −5.1%** · p=0.654
   - **R2** strategies ranked by ROI (v1 n=59 −5.1% RANKED-not-significant; v2 n=4 −3.7% NO EVIDENCE)
   - **R3** track-B frozen-snapshot top ROI groups (ev≥0.05 → +66.8% n=14; gates≥8 & ev≥0.05 → +66.2% n=12; …),
     with the explicit "no Bonferroni-significant group — hypotheses, not proven edges" caveat
   - **R4** the two discriminating filters: BET +34.1% vs REJECT −10.1% (+44.2 pts); `risk_limits` pass +34.1% vs fail −10.1% (+44.2);
     `edge_ev` +34.3; `edge_vs_market` −38.8 (counter-productive)
   - **R5** ROI by gates-passed (6/10 +6.9% … 9/10 +71.2% n=8) and by entry price band; **R5b** best individual signals by ROI (#106 +228.4% …)
   - **R6** two independent reproduction tracks with exact commands, fingerprints (`935eb82c…` input / `21c2dc8e…` result; track B manifest check)
     and a report reading-order table; honest bottom line (no validated edge; grow the resolved sample first)
   - "Start here" list now opens on the ROI front page; all links verified to exist.
2. **`reports/ROI_RANKING.md` restored** — was referenced by README but missing from the tree (broken link).
   Regenerated from the committed frozen snapshot (`python -m savehumanity.roi_rank rank`); `rank --check` → `check OK`.
3. **`roi_rank__sh6cae3694` artifacts refreshed** after DB drift from the scheduled collect workflow: field-by-field
   diff confirmed **only the 5 provenance fields changed** (db/finals sha, payload sha, ran_at). No measured number moved.
   `reports/ROI_ANALYSIS.md` now pins current hashes. This fixed the only 2 failing tests in the suite.
4. **`SUPREME_MASTER_RESEARCH_LINKS.md`** — appended 2026-12-29 addendum with the ROI read-order (1→7).
5. **`SUGGESTIONS_AND_CHANGES.md`** — added S37–S41 (implemented vs queued).

## Verification (all run this session)

- `python3 -m savehumanity.signal_roi --verify` → **REPRODUCTION MATCH** (exit 0)
- `python -m savehumanity.roi_rank rank --check` → **check OK** (exit 0)
- Field-by-field diff old vs new `roi_rank__sh6cae3694` payload → only `db_sha256`, `finals_sha256`, `payload_sha256`, `ran_at_epoch`, `ran_at_iso` differ
- Every number in the new README section cross-checked against `data/roi/signal_roi_latest.json` (strategies, gate counts, price bands, decisions, gate diagnostics, calibration) and `reports/ROI_RANKING.md` (top groups, BET/REJECT, gates≥8)
- **Full test suite: 1770 passed, 1 skipped, 4 xfailed, 5 xpassed** (venv `.venv-roi`, requirements.txt)

## Known issues / next steps

- `FILE_MANIFEST.json`/`file_registry.json` not regenerated (pipeline-owned; avoid stomping the canonical cycle) — tracked as S41.
- 63 resolved is still far below the n≥30-per-group comfort zone for non-NBA categories; NBA pending queue = 160.
  The scheduled backfill (`.github/workflows/h2f9a7c3d15__roi_ranking.yml`) is the only lever that grows the resolved sample.
- Non-sports categories (weather/elections/politics/mentions/culture) still have **0 scored signals**; per track-A §13 no category
  has 100+ settled markets with pre-close quotes (NBA best: 30/649, 4.6%). Price history must be snapshotted before category ROI is measurable.
- Model beats the market on Brier (0.2069 vs 0.2121) and log-loss (0.6041 vs 0.6089) yet net ROI is −5.1% — entry rule
  paying ≤ model fair value (limit below the ask) is the top proposed experiment (SIGNAL_ROI_RANKING §16.2), untested at n=63.

_No real-money code path was touched. Kalshi demo only; `ALLOW_REAL_MONEY=False` unchanged._
