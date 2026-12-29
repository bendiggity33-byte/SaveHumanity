# Session log — arena/e521ce73-savehumanity (2026-12-29, "Kalshi github 4.0")

Task: *"turn our ROI analysis and make it simple to understand and way to
reproduce the results and rank best signals by ROI."*

## Audit (what existed)
- Three different "ROI" numbers coexisted and were easy to confuse:
  1. Model-implied/expected ROI (gate_tournament leaderboard, 432 configs,
     top +107.61%, settled_n=0) — a prediction, not money.
  2. Realized ROI (settlement_replay__sh5b82e809, frozen 144-config grid,
     ladder stakes, fee rate 0.07 assumed) — the only ground truth.
  3. Recorded demo-trade PnL (trades table, 2 closed, −$0.59 = −12.19%).
- The 144 realized configs collapse to **5 distinct bet sets**
  (16/4/16/4/104 configs merged); best book n=9, +$4.81, +22.67%, p=0.65.
  0 stable halves, 0 Bonferroni-significant (α=0.05/144).
- Settled pool: 51 signals (all SH-STRAT-005 v1, all NBA) but only
  14 games / 27 tickers — effective n is games, not signals.
- Stored-BET baseline: n=10, +$2.13 on $23.70 = +9.01%, p=0.83.

## Built
- `savehumanity/roi_ranking.py` (canonical, read-only over the DB, reuses the
  frozen replay resolver/staking/grid):
  - ranks **every distinct settled signal** (27, ticker+side, earliest first)
    by stake-free 1-contract realized ROI, with ladder-stake ROI alongside
    and the ex-ante EV rank (predictive vs descriptive made visible);
  - ranks gate configs as **distinct books only** (fingerprint dedup),
    bootstrap ROI CIs (seed 42), Bonferroni + stability flags, RANKABLE tier
    (n≥20 settled bets + stable + significant — none qualify yet);
  - breakdowns by strategy/category/gates/price bucket/EV sign/stored
    decision with Wilson CIs and distinct-game counts;
  - plain-English verdict + the 3-number confusion table;
  - `--check` mode: recompute and diff vs stored JSON (exit 1 on drift).
- Outputs: `reports/ROI_RANKING.md`, `data/roi_ranking.json`,
  `data/roi_signals.csv` (27 rows), `data/roi_configs.csv` (5 rows).
- `tests/test_roi_ranking.py` — 12 tests: pure helpers + integration
  cross-checks against the frozen replay payload (stored-BET, settled
  counts, distinct books, EV-sign groups) + DB byte-hash unchanged +
  build reproducibility.
- README "Start here for ROI" pointer; SUGGESTIONS_AND_CHANGES S-e52-1..3.

## Key findings (verified, not invented)
- Best realized signal: #106 OKC (+239.9% 1-contract ROI, EV rank #3).
  Worst/best irony: model's #1 ex-ante pick #81 ($0.02, EV +$0.239) LOST.
- Positive-EV settled signals: +28.03% 1-contract ROI (n=20, 11 games) vs
  EV≤0: −17.24% (n=31, 13 games) — directionally sane, CIs overlap widely.
- **No gate configuration is proven profitable.** Constraint is settlement
  count (14 games), not gate tuning.

## Verification
- `python -m savehumanity.roi_ranking` → settled=51, games=14, books=5,
  stored-BET +9.01%, best book +22.67% (matches frozen replay exactly).
- `python -m savehumanity.roi_ranking --check` → OK, exit 0.
- `pytest tests/test_roi_ranking.py -q` → 12 passed.

## Next actions (ordered)
1. Keep settling demo trades; re-run `--check` after each ingest cycle —
   promote nothing until a book is Bonferroni-significant + stable + n≥20.
2. Wire `roi_ranking --check` into the canonical v4 workflow (owner: #71
   consolidation; not added here to avoid workflow-scope overlap).
3. Expand settled universe beyond NBA moneylines (other categories in the
   directive: weather/politics/crypto/mentions) via the same resolver rules.
4. Optionally surface ROI_RANKING on the dashboard.

## Continuation ("Go", same session)
- **Workflow wired**: v4 canonical cycle now runs `roi_ranking` + `--check`
  in live mode before commit-back (YAML validated).
- **Category coverage added** to payload/report: NBA is the only category
  with signals (177 non-seed, 51 settled, 50 pending distinct tickers,
  24 trades). Frontier with resolutions but zero signals: NFL 616,
  NCAA Football 565, NCAA MBB 606, NCAA WBB 620, Economics 373, Crypto 137,
  Esports 85, Weather 40. No ROI claim is possible there until per-category
  estimators + frozen preregistrations exist.
- **Dashboard**: new `roi.html` page + `dashboard_data.json` roi block;
  graceful fallback when payload missing. Dashboard tests pass.
- **ESPN Dec-28 settlement attempt**: sandbox bash cannot reach
  site.api.espn.com (SSL blocked); fetch_page works but returns chunked
  JSON — manual transcription into the finals DB was rejected on
  provenance grounds (sha256/source integrity). Finals DB's Dec-28 rows
  are a different slate (no MIN@DEN or CLE@BOS). Proper path is the
  Actions collectors; the resolver + ROI `--check` will pick the games
  up automatically once ingested. No numbers changed this continuation:
  settled=51, books=5, stored-BET +9.01% (recomputed + `--check` OK).
