# Session log — arena/3107b37b-savehumanity ("Kalshi github 4.0", ROI simplification)

## Task (user, verbatim core)
"Turn our ROI analysis and make it simple to understand and way to reproduce
the results and rank best signals by ROI." (Plus the standing autonomous
research directive; no live Kalshi access from sandbox — demo credentials live
only in GitHub Actions secrets, so no trades were attempted.)

## Audit findings (verified by execution, not assumed)
- ROI existed in `savehumanity/leaderboard.py` (demo DB book) and
  `savehumanity/analysis.py::analyse_trades` (ledger book), but the ledger
  loader (`pipeline.merge_outcomes`, per docstring) did not exist anywhere.
- Demo DB book: 24 trades, 2 settled/closed, ROI = -0.59/4.84 = -12.19%
  (matches committed leaderboard). 50% win rate, still losing — good teaching example.
- Ledger book: 2,015 real evaluations, 80 real settled pick rows on only
  5 distinct tickers; as-recorded ROI +397.76% for SH-FULLGAME-FADE-BLEND-V1.
- Data defects: 71 settled rows NO-priced at YES price; 50 rows' ledger
  outcomes contradict DB market_resolutions. Recomputed PnL matches stored PnL
  on all 80 real rows (<1.5c), so defects are in recorded price/outcome, not arithmetic.

## Implemented
- `savehumanity/analysis.py`: added `merge_outcomes()` + `records_from_ledger()`
  (recompute PnL via `trade_pnl`, keep `pnl_stored` for audit). Pure addition.
- `savehumanity/roi_report.py` (new): one-command ROI for BOTH books (never
  blended); integrity quarantine flags; RANKED requires >=30 counted settled
  on >=30 distinct markets; deterministic JSON (sans generated_at), input
  hashes, per-trade CSV; `--check` mode.
- Generated: `reports/ROI_LEADERBOARD.md`, `reports/roi_leaderboard.json`,
  `reports/roi_trades.csv` (88 settled rows: 2 demo + 86 ledger incl. 6 synthetic).
- `docs/ROI_SIMPLE_GUIDE.md`: plain-English formula, worked example, ranking
  rule, why the ledger headline changed, glossary, limitations.
- CI: `roi_report --check` step in `.github/workflows/ci.yml`.
- README pointer section; LIMITATIONS rows ROI-1..ROI-4.

## Headline results (this session's data snapshot)
- Demo book: SH-STRAT-005-...-v1 PROVISIONAL, -12.2% ROI (2 settled, 2 markets).
- Ledger book: SH-FULLGAME-FADE-BLEND-V1 +397.8% as recorded (80 rows/5 markets);
  -103.6% ROI on 10 counted rows / 2 markets after quarantine. PROVISIONAL.
- Nothing RANKED in either book. SH-PROP-9OF10-V1: 0 settled.

## Verification
- `tests/test_roi_report.py`: hand-computed fixtures (formula, ranked rule,
  NO-price flag, settlement-conflict flag, stored-mismatch flag, synthetic
  separation, book separation, loader, run/check/tamper, empty inputs, live smoke).
- `--check` passes on committed outputs; tampered JSON correctly exits 1.

## Next session (resume here)
1. Fix upstream ledger defects ROI-1/ROI-2 (record side price for NO bets;
   settle from exchange resolutions) — do not edit historical rows.
2. Dedupe ledger publishes per market (ROI-3) at the pipeline level.
3. Accumulate >=30 settled trades on >=30 distinct markets per strategy
   (demo settling via Actions cycles) before any promotion/tuning.
4. Re-run `python3 -m savehumanity.roi_report` after any data landing; CI --check enforces.
