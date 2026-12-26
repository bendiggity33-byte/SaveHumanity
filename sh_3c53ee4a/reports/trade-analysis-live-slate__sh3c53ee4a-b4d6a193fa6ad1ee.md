# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated 2026-12-26T21:25:03Z UTC · Session arena-3c53ee4a · Label: LIVE SLATE — Kalshi DEMO_

> Every decision below — accepted or rejected — carries its reasoning, the 10 validation-gate verdicts, model vs market probabilities, estimator disagreement (headline confidence), and 1-unit sizing. Projection numbers are never blended into bet records.

## 1. Every trade / candidate decision (reasoning for entry AND exit)
| Candidate | Strategy | Type | Ticker | Side | p_model | p_market* | Disagree | Gates | GateOK | Execution |
|---|---|---|---|---|---|---|---|---|---|---|

* p_market = de-vigged market probability. Disagreement = |pA−pB| is the primary confidence signal; blends appear in per-trade detail below.

### Per-trade reasoning (why entered, why exited/not entered)

## 2. Ranking — best performing event types
| Event type | Candidates | Demo-placed | Gate-passed | Performance |
|---|---|---|---|---|

## 3. Ranking — trades & strategies (settled only)
_No settled trades yet — rankings populate automatically after official-finals settlement. Empty is the honest state at first run._

## 4. Weather markets — forecast vs price investigation
- No weather candidates evaluated yet in this run. The weather module joins NWS forecast revisions (temperature/PoP diffs) to Kalshi weather ticks; see docs/METHODOLOGY.md §Weather.

## 5. Sharp moves (≥ $0.10) — cause hunting
- None detected in stored ticks yet.

## 6. Questions whose answers would most increase performance
- Does the 8/10-gate band (75–89% pass) actually make money OOS, or should the threshold rise to 90%? (IMP-02)
- Which gates discriminate winners from losers in ablation — and which two gates are pure noise right now?
- How large is estimation error in the Kalshi fee model vs realised demo fills? (IMP-01)
- Do NWS forecast revisions move Kalshi weather prices, with what lag, and is the lag tradeable? (IMP-03)
- How much do Out-star injuries move teammates' prop means in sims vs reality? (IMP-04)
- Is closing-line value positive per strategy? (IMP-05) — the cleanest promotion criterion.
- What is measured rho for same-game player-leg pairs, and how badly does the naive product overprice parlays?
- Does Estimator B's market anchor beat pure model OOS once n≥100 — if not, is the 'model' adding anything?
- For NFL/NCAA: can official feeds be parsed reliably enough to pass provenance gates, or do those leagues stay projection-only?
- What spread/quote-age limits maximise fill quality on the demo book without missing moves?

## 7. Limitations (manual review)
- Sandbox egress reaches only github.com/npm/pypi: live Kalshi/NBA/NWS calls were attempted and failed closed; live collection runs in GitHub Actions.
- KALSHI demo secrets are GitHub Actions secrets only; if absent, trading stays evaluate-only and every run logs why.
- Fee model is a documented assumption until calibrated against realised demo fills.

## 8. Flagged for review
- See docs/FLAGGED_FOR_REVIEW.md (unverified endpoints, fee-model assumption, home-team=yes mapping assumption, sandbox network limits).
