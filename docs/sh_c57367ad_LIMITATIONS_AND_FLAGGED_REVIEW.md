# Limitations & Flagged-for-Review — sh_c57367ad

Generated 2026-12-26T21:24:37Z. Items here do NOT block research; they need human/tooling review.

| # | Limitation | Evidence | Workaround / owner |
|---|-----------|----------|--------------------|
| 1 | Sandbox egress only allows GitHub/PyPI/npm; Kalshi demo, NWS, ESPN return connection failures locally | Auth check verdict: `NO_LIVE_CONNECTION (no credentials and/or egress blocked) -> paper mode; research continues on collected archive` | Live collection runs in GitHub Actions with `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` secrets (`.github/workflows/sh_c57367ad_daily_cycle.yml`) |
| 2 | No Kalshi demo credentials in this sandbox environment | `credentials_present=False` | Paper accounting only; rows labeled PAPER, never relabeled placed |
| 3 | Seed slate is SYNTHETIC; provenance gate fails by design | seed warning field; G02 FAIL on all seed sports evals | Official-feed Actions run populates real provenance; seed used for projections/paper research only |
| 4 | Fee formula is canonical approximation `0.07·C·P·(1−P)` (unrounded) | savehumanity/gates.py `fee_estimate` | Verify against demo-account fee schedule; EV pennies near $0.05 High-tier threshold are provisional |
| 5 | Archive covers ~35 hours (Dec 25–26) only; calibration join is small (n=39) | `data/sh8b3f2a9c_8753329b_time_price.jsonl` | Accumulate ≥30 days via scheduled Actions collector before trusting bucket calibration |
| 6 | Travel miles = 0 for fictional seed teams (no sourced arena table applies) | evaluate_seed_slate ctx | Wire `data/arena_coordinates.csv` for real teams in live runs |
| 7 | Parlay copula rho=0.10 is an assumption | build_parlays | Re-measure rho on official player logs; canonical simulation measures joint directly from shared pace |
| 8 | Weather real-fetch census failures are sandbox TLS egress, not NWS outages | weather_study() | Poll NWS from Actions runners |
| 9 | Connected-app connectors: none connected in this session; GitHub is the coordination surface | PROJECT_BOARD.md claim | Manual review: connect GitHub Project if desired; repo-local board is maintained meanwhile |
| 10 | Sharp-move news links are constructed search URLs, unverified | reports/sh_c57367ad_TRADE_ANALYSIS_STRATEGY_RESEARCH.md | Human/agent verifies and replaces with article URLs in follow-up |

## Flagged for review (unverified items)
- Home-win-rate priors per league until official finals feed seeds them (measured from seed finals locally).
- MARGIN_SD / PYTH_EXPONENT literature values (see estimators.py) pending out-of-sample recalibration.
