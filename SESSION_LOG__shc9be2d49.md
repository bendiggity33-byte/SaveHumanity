# Session log — arena/c9be2d49-savehumanity (shc9be2d49), 2026-12-29

Branch: `arena/c9be2d49-savehumanity` (from `8d8f4d2` on main). Demo-only. No trades placed.

## Goal taken from the directive
Make the ROI analysis simple to understand, reproducible from one command, and able to
rank signals by ROI.

## Baseline (verified)
- Test suite green at session start (`pytest`, ~110 s).
- Canonical DB `data/savehumanity.db`: 297 signals (21 BET / 276 REJECT, all YES side),
  85 distinct tickers, 120 synthetic SEED rows, 4,160 `market_resolutions`.
- The existing settlement replay (sh5b82e809) answers a different question: it uses
  ladder staking and a 144-config gate grid. It is hard to read and not a plain ranking.

## Work done
1. `savehumanity/roi_ranking__shc9be2d49.py`: stdlib-only ROI ranking.
   - Read-only sqlite, no network. Excludes SEED rows and unresolved markets, with counts.
   - Primary sample = first signal per (strategy, market). A first version used
     per-market only, which hid the v2 strategies behind the v1 emissions. Caught in the
     report output and fixed.
   - Ranks groups by ROI with Wilson CI on win rate, bootstrap CI on ROI, bootstrap
     p(mean≤0), and max drawdown. Groups under 5 markets are shown but not ranked.
   - Fixed seed, sorted output, sha256 of DB and code in the report.
2. `scripts/reproduce_roi.sh`: one-command reproduction. Verified: two reruns give
   identical SHA-256 for both outputs.
3. `tests/test_roi_ranking__shc9be2d49.py`: 13 tests on a synthetic DB (math, exclusions,
   dedupe rule, min-n rule, read-only, byte-identical reruns, no-network import check).
4. Outputs: `reports/ROI_RANKING__shc9be2d49.md`, `data/roi_ranking__shc9be2d49.json`.
5. README section, master-links entry, suggestions and flagged-for-review entries.

## Results (see report for the full tables)
- 51 of 297 signals settled, 27 independent (strategy, market) samples on v1.
- BET ROI +27.4% (n=10, CI −67% to +117%, p=0.26). REJECT ROI −9.8% (n=25, CI −44% to +24%).
  The gate direction is right but not significant.
- v2 strategies: 88 signals, 0 settled (markets close Jan 2027).

## Not done this session (with reasons)
- No new data collection. The sandbox can only reach github.com, api.github.com,
  registry.npmjs.org, pypi.org and files.pythonhosted.org. Kalshi, ESPN, NBA, injury and
  weather sources are unreachable from here. Collection stays with the existing
  GitHub Actions cycles that hold the secrets.
- Weather, culture, elections, politics and mentions categories: not built. They need new
  data sources that this sandbox cannot reach. Logged in FLAGGED FOR REVIEW.
- Demo order placement: none. The read-only auth check was not re-run because the sandbox
  cannot reach Kalshi.

## Next (highest value first)
1. Once v2 markets resolve, rerun `scripts/reproduce_roi.sh` and compare v1 vs v2 on
   identical markets. This is the first real out-of-sample test.
2. Add a fee-free gross view as the default ranking if the assumed fee is not confirmed.
3. Reconcile the flat 1-contract ROI here with the ladder-staked ROI in the settlement replay.
