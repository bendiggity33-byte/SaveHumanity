# CHECKPOINT — session sh73ffd36c (2026-12-29), branch arena/73ffd36c-savehumanity

Resume here. Demo/paper only. Read in order:
1. `reports/SESSION_2026-12-29__sh73ffd36c__BACKTEST_AND_410FIX.md` — what changed and why.
2. `reports/BACKTEST_TOURNAMENT__sh73ffd36c.md` — 195-config results (nothing beats sharp prices after fees).
3. `LIMITATIONS_AND_FLAGGED_REVIEW.md` rows L35–L37; `SUGGESTIONS_AND_CHANGES.md` S37–S41.

## Done this session
- Kalshi HTTP 410 read-endpoint migration fixed (read-host GET routing; orders refused on read host; standalone auth_check repaired). Tests: tests/test_kalshi_read_routing__sh73ffd36c.py.
- External datasets ingested to data/external/ (MANIFEST.json, sha256): Pinnacle odds+results 20,401 games; SBR NBA/NFL 2011-2021 16,828; 538 NBA Elo 63,138.
- savehumanity/backtest_tournament.py (~3.3 min full run): pre-registered (data/preregistrations/backtest_tournament__sh73ffd36c.json), walk-forward leak-tested, MC-validated. Wired into savehumanity-v4-cycle daily live job.
- Kalshi DB tick/jump refresh: data/kalshi_db_analysis__sh73ffd36c.json (164 jumps >=10c; only 2/600 resolved tickers ticked).

## Next highest-value tasks (in order)
1. Confirm 410 fix on next Actions collect/live cycle (check pipeline_summary errors=[] and price_ticks_recorded>0).
2. S39: NCAA dated game-log ingestion (GitHub search 2026-12-29 found only end-of-season KenPom ratings — rejected as lookahead-prone, L38); SBR 1H/2H quarter-market study.
3. S38: ridge-blend amendment v2 (in-sample test first; new pre-registration hash required).
4. S37: audit live slate path for sub-5c/above-95c artifact-price bets (mirror backtest precondition).
5. S40: tick short-dated series near settlement in Actions collect.

## Verification
- Full suite: see PR. New modules stdlib-only (no new deps).
- Reproduce backtest: `python -m savehumanity.backtest_tournament` (needs data/external/ present; --quick for NBA/NFL/NHL/MLB subset ~45s).
