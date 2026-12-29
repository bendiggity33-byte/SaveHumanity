# Session checkpoint — arena/b0bd743b-savehumanity (2026-12-29)

**Done**
- `savehumanity/roi_ranking.py` — one command: `python -m savehumanity.roi_ranking` (rebuild), `--check` (verify committed results reproduce).
- Outputs: `reports/ROI_RANKING.md`, `data/roi_ranking/{roi_ranking.csv,roi_ranking.json,signal_outcomes.csv}`.
- `tests/test_roi_ranking.py` — 12 tests (hand-computed cases, dedupe regression, determinism, DB read-only, tamper detection).
- Full suite green. Registry (`file_registry.json`) updated for touched files only.

**Bug found and fixed before publishing**
- First-row-of-any-kind dedupe dropped 17 later BET rows after an earlier REJECT on the same ticker. Now first-trigger per rule.

**Current results (roi-ranking-v1, DB as of build)**
- 297 signal rows, 113 strategy×market pairs, 51 settled, 14 placeholder-quote entries (excluded from ranking).
- Cohorts RANKED (≥30 events): 0 of 48. Best point ROI is provisional: SH-STRAT-005-v1 R6_ev_ge_5c, +28.2% on 5 events, CI includes zero.
- Realized demo book: 24 trades, 2 closed, PnL -$0.59 on $4.84 (ROI -12.2%); 22 open/resting.

**Open / next**
- S15: join `price_ticks` at signal time for placeholder detection.
- S16: keep accumulating settled events; re-run `roi_ranking` after each settlement cycle; promote cohorts only at ≥30 events with CI > 0.
- Not yet done in this checkpoint: GitHub Actions scheduling for the ranking; leaderboard history append; demo-trade execution (kept out of scope for this step).
