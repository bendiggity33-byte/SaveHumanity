# Scientific Method — Hypothesis, Protocol, Promotion Rules

## Hypothesis
H1: Full-game simulation probabilities (blend of two independent estimators, market-anchored)
predict verified outcomes better **out-of-sample** than either estimator alone and better than
the market-implied probability alone. H0: no such improvement (differences are noise).

## Protocol (implemented, not aspirational)
1. **Pre-registration**: each strategy's signal, thresholds, universe and settlement rule are frozen
   with a digest before its first bet (`strategies/*.json`, DB `preregistrations`). Changing thresholds
   requires a new version — never silent in-sample tuning.
2. **Sealed predictions**: every pick is hash-chained into the ledger before tip; verification is
   mechanical (`scripts/settle.py`, exit code reflects chain integrity).
3. **Walk-forward evaluation** (`analysis.walkforward_oos`): for each verified final in date order,
   inputs come ONLY from prior games (PF/PA averages → ratings, prior W/L, prior overall home-win
   rate pinned — never fitted on the future). This removes the leakage in snapshot-based backtests.
4. **Metrics**: log-loss (primary), Brier, calibration bins (predicted vs empirical per decile),
   paired t-statistic on per-game log-loss differences (blend−A, blend−B). Disagreement between
   estimators is reported as the confidence signal, with its mean tracked over the OOS window.
5. **Gates as the decision rule**: a trade needs ≥8/10 gates (75%) including all hard gates;
   staking is standardized to ≤1 unit by edge/EV/disagreement. Rejected candidates are retained
   for false-reject analysis (`analysis.suggest_improvements` proposes — humans/new pre-registrations dispose).
6. **Settlement**: only from verified official finals (one row per game: date, teams, final + quarter
   scores). Synthetic rows are labelled `synthetic-*` in source and never counted as market evidence.

## Promotion / rejection rules
- A strategy version is **promoted** only if, on ≥100 walk-forward scored games, blend log-loss <
  min(A, B) log-loss AND calibration bins are monotone-ish (|mean_pred − empirical| < 0.08 in bins with n≥20).
- A gate is **re-tuned** only via the false-reject analysis + a fresh OOS window + new pre-registration.
- If blend does not beat the market anchor once closing-line log-loss is measured at scale
  (`closing_lines` table), the anchor weight shifts to the market automatically via inverse-log-loss
  weighting — the system degrades gracefully toward the market instead of forcing bets.

## Reproduce
`python scripts/backtest.py` → `reports/BACKTEST_OOS.md` (tables) + `data/backtest_latest.json`.
Tests: `tests/test_system.py::test_walkforward_no_leakage`.
