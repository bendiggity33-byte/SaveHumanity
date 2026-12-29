# Session checkpoint — arena/ecafc3be (Kalshi GitHub 4.0 ROI)

Date: 2026-12-29 UTC

## Objective completed

Turn the existing settlement replay into a simple, auditable, reproducible ROI
answer and rank the best signals without presenting small-sample luck as a proven
edge.

## Implementation

- `savehumanity/roi_analysis.py`: one-command read-only analysis.
- Frozen input: settlement replay v2 (Kalshi resolutions, then linked official
  finals fallback), SHA-256 recorded in every JSON output.
- Formula: net settlement P&L after the project's labeled fee assumption divided
  by executable entry cost. Open positions and model-implied EV are excluded.
- 144 searched configurations are collapsed to 5 unique signal sets.
- Repeated pipeline observations are handled by ticker-cluster bootstrap; the
  individual table keeps the earliest signal for each ticker+side.
- Evidence status ranks before ROI. `VALIDATED` requires at least 30 independent
  tickers, positive chronological halves, Bonferroni significance, and a positive
  cluster-bootstrap 95% lower bound.
- Pattern slices cover gate count, entry price, confidence, strategy, category,
  and league. Missing categories are not populated with fictional results.
- Outputs: Markdown, JSON, CSV, and zero-build HTML dashboard.
- Canonical v4 workflow regenerates the leaderboard after its live gate tournament.

## Current result (not a profitability claim)

Production-emitted signals: 10 settled independent tickers, 4 wins, $23.70 cost,
+$2.13 net, +9.01% observed hold-to-settlement ROI. Ticker-cluster 95% interval:
-79.38% to +99.44%. Status: `TOO_SMALL`; no signal is validated.

## Verification

- Focused ROI tests: 4 passed.
- Dashboard regression tests: 14 passed.
- Full suite before registry regeneration: 1,579 passed with only two expected
  registry-current failures caused by the newly added files.
- Registry regenerated; focused ROI + both registry invariants: 6 passed.
- `git diff --check`: clean.

## Next autonomous checkpoint

Collect verified, executable-entry settlements until at least 30 independent
markets per preregistered strategy/category. Do not tune against the current ten.
Prioritize category-specific frozen strategies for weather, culture,
elections/politics, and mentions, because the current realized eligible sample is
NBA-only. Reconcile observed demo fill fees before replacing the frozen fee
assumption.
