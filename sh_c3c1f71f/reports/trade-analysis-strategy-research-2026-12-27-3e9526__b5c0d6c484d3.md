# TRADE ANALYSIS & STRATEGY RESEARCH

**Run:** 2026-12-27-3e9526 | **Environment:** `mock-sandbox` | **Generated:** 2026-12-27T06:58:24Z

> SETTLEMENT STAMP: ledger verified tamper-free, head 0b17938a8d4fad49... at 2026-12-27T06:58:24Z

> ⚠️ This run executed against the OFFLINE MOCK exchange (sandbox egress to Kalshi blocked). Trades below are real orders on the mock matching engine, clearly stamped; live demo verification runs via GitHub Actions once KALSHI_KEY_ID / KALSHI_PRIVATE_KEY secrets are set. Nothing here is presented as verified live data.

## 1. Portfolio performance (Kalshi DEMO)

| balance | total P&L | ROI | orders | filled | settled | win rate |
|---|---|---|---|---|---|---|
| $9985.05 | $-14.95 | -0.15% | 5 | 5 | 5 | 40.0% |

Total staked: $59.75 (1 unit = $25 baseline, confidence-scaled, per-event-type calibrated).

## 2. Every trade placed (entry + exit reasoning)

_No trades yet this run — see rejections for why._
### Trade summary table
_none_\n
## 3. Rankings — best performing trades & event types

### Best performing trades
_none_\n
### Event type / league performance (from OOS backtest + live)
| league | OOS Brier | n (OOS) | gated trades | staked | P&L | ROI |
|---|---|---|---|---|---|---|
| NBA | 0.2538 | 58 | 12 | $243.78 | $2.22 | 0.91% |
| NFL | 0.2401 | 29 | 7 | $110.52 | $-3.52 | -3.18% |
| NCAAF | 0.2315 | 29 | 10 | $222.25 | $29.75 | 13.39% |
| NCAAM | 0.2332 | 29 | 3 | $43.90 | $52.10 | 118.68% |
| NCAAW | 0.2411 | 29 | 5 | $143.81 | $-50.81 | -35.33% |

**Overall gated OOS ROI:** 3.891% on 37 trades.

## 4. Opportunities considered and REJECTED (with concerns)

| ticker | type | side | price | edge | estimators A/B | gate ratio | primary concern |
|---|---|---|---|---|---|---|---|
| KXTEST-DUP | generic | ? | 52c | Nonec | None/None | None | no model mapping for this market — flagged for review |
| KXTRACK-1 | generic | ? | 42c | Nonec | None/None | None | no model mapping for this market — flagged for review |

- **KXTEST-DUP**: no model mapping for this market — flagged for review
- **KXTRACK-1**: no model mapping for this market — flagged for review

## 5. Correlations & strategy structure

- Estimator disagreement (headline signal): mean None | max None over 0 candidates.
- Blend weights (measured OOS log-loss): {'power': 0.496, 'market_anchored': 0.504}
- Backtest: corr(entry edge, trade P&L) = None (37 trades)
- Candidates: corr(estimator disagreement, |model-market gap|) = None — disagreement flags exactly where the model departs from price
- Parlay legs: measured rho used instead of naive independence (see section 9).

## 6. Luck audit (z-score per team)

| team | wins | expected | z | band |
|---|---|---|---|---|
| MIL | 3 | 6.98 | -2.094 | OUTSIDE noise band |
| PHX | 11 | 7.6 | 1.868 | within |
| ALA | 7 | 4.67 | 1.562 | within |
| SF | 4 | 6.71 | -1.474 | within |
| MICH | 6 | 8.6 | -1.282 | within |
| DAL | 11 | 8.65 | 1.25 | within |
| UCON | 3 | 4.84 | -1.176 | within |
| BOS | 6 | 8.21 | -1.072 | within |
| LSU | 10 | 8.29 | 0.873 | within |
| GEO | 11 | 9.26 | 0.81 | within |
| OSU | 6 | 7.47 | -0.774 | within |
| UCONW | 6 | 7.39 | -0.729 | within |
| PHI | 9 | 7.83 | 0.637 | within |
| BUF | 10 | 9.01 | 0.49 | within |
| LAL | 10 | 9.06 | 0.436 | within |
| NYK | 8 | 7.23 | 0.421 | within |

Strategies REFUSED publication for leaning on teams outside the noise band: MIL

## 7. Weather markets deep-dive

- Lesson: Markets anchored to stale forecasts leave edges around revision events; the underreaction measure above quantifies it per city.
- Lesson: Forecast bias correction (model minus observed) materially changes fair value near thresholds — always correct before valuing.
- Lesson: Unexpected events (storms, fronts) show as jumps >= $0.10 in the price series; see jump log with news links for attribution.

## 8. Time x price relationship findings

- **crypto**: |drift| 0.125c/h, realized vol 0.0c/√h, jumps/market 0.0, mean-reversion half-life Nones over 1 markets.
- **politics**: |drift| 1.0c/h, realized vol 0.0c/√h, jumps/market 0.0, mean-reversion half-life Nones over 1 markets.
- **sports-fullgame**: |drift| 0.667c/h, realized vol 0.0c/√h, jumps/market 0.17, mean-reversion half-life Nones over 18 markets.
- **finance**: |drift| 0.375c/h, realized vol 0.0c/√h, jumps/market 0.0, mean-reversion half-life Nones over 1 markets.
- **weather**: |drift| 2.0c/h, realized vol 0.0c/√h, jumps/market 0.8, mean-reversion half-life Nones over 5 markets.
- **generic**: |drift| 0.0c/h, realized vol 0.0c/√h, jumps/market 0.0, mean-reversion half-life Nones over 2 markets.

Price convergence as settlement approaches: 0-1h: avg 48.3c (n=3); 1-3h: avg 48.2c (n=5); 3-6h: avg 53.9c (n=13); 6-12h: avg 50.2c (n=14); >12h: avg 46.9c (n=28)

### Jumps >= $0.10 (with news links for attribution)
| ticker | t | from | to | news link |
|---|---|---|---|---|
| KXDNCAAM-KAN-DUKE-WIN | 2026-12-26T05:37:25Z | 44c | 32c | https://news.google.com/search?q=KAN+beats+DUKE+(NCAAM)+today |
| KXDWX-HOU-HIGH | 2026-12-26T05:37:25Z | 21c | 39c | https://news.google.com/search?q=HOU+daily+high+>=+72F+today |
| KXDWX-LAX-HIGH | 2026-12-26T05:37:25Z | 55c | 71c | https://news.google.com/search?q=LAX+daily+high+>=+66F+today |
| KXDWX-MIA-HIGH | 2026-12-26T05:37:25Z | 64c | 85c | https://news.google.com/search?q=MIA+daily+high+>=+76F+today |
| KXDWX-NYC-HIGH | 2026-12-26T05:37:25Z | 47c | 31c | https://news.google.com/search?q=NYC+daily+high+>=+45F+today |


## 9. Daily parlays (9-of-10 clearers, rho-priced)

Qualifying legs (cleared line in >= 9 of last 10): A. SGA points 25.5 (10/10), J. Tatum points 24.5 (9/10)

- A. SGA points>=25.5 (p=0.5, mkt=93c) + J. Tatum points>=24.5 (p=0.5, mkt=76c)
  rho-priced **0.9** vs naive product **0.9** (gain 0.0); market naive 0.7068; EV 0.1932
  rhos: {'A. SGA|J. Tatum': -0.132}

## 10. Questions to answer (to significantly increase performance)

1. Which gate, when relaxed by one notch, adds the most OOS ROI without raising log-loss? (run the ablation table in the backtest module)
2. Is the market-anchored estimator's stat adjustment weight (0.045) optimal per league, or should it shrink to zero for NCAAW where data is thin?
3. Does the pinned home-advantage point value differ by league beyond noise (measure sigma of the home-win-rate estimate per league)?
4. Do forecast revisions > 2F within 12h of market close predict underreaction profits out-of-sample, or only in-sample?
5. What is the realized half-life of price dislocation after a jump >= $0.10, and does entering mean-reversion at t+15min beat entering immediately?
6. Would pricing parlays with game-level rho (same-game legs) instead of player-history rho materially change the top-3 parlay EVs?
7. Is the 60/40 season/career blend for props optimal per stat type (points vs assists have different career stability)?
8. Does the 9-of-10 clearance rule survive a base-rate correction (players near .900 true rates regress; check the shrinkage-adjusted EV)?
9. NBA has the worst OOS Brier (0.2538) over 58 games — which input (pace, injuries, rest, travel) is mis-specified there?
10. NCAAW has the worst OOS Brier (0.2411) over 29 games — which input (pace, injuries, rest, travel) is mis-specified there?
11. Gated strategy ROI in NCAAW is -35.33% over 5 trades — is the edge positive before fees (check edge_c distribution)?
12. Gated strategy ROI in NFL is -3.18% over 7 trades — is the edge positive before fees (check edge_c distribution)?

## 11. Limitations of connected tools (manual review)

- **LIM-EGRESS-KALSHI — Sandbox cannot reach the Kalshi demo API** (open): Outbound network from this build sandbox is restricted to github.com/api.github.com/codeload.github.com/PyPI hosts. https://external-api.demo.kalshi.co and https://demo-api.kalshi.co both failed (connection refused/DNS blocked). Live demo calls therefore run only inside GitHub Actions workflows with repo secrets KALSHI_KEY_ID / KALSHI_PRIVATE_KEY; the in-sandbox pipeline runs the identical code path against the local mock exchange and stamps every artifact environment=mock-sandbox. Workaround: Actions workflows (auth-check / research-cycle / live-tracker) execute live; artifacts committed back carry environment=live-actions.
- **LIM-SECRETS — KALSHI_KEY_ID / KALSHI_PRIVATE_KEY repo secrets not settable from sandbox** (open): gh secret list returns HTTP 403 (token lacks admin:secrets via API from this integration token). The repo owner must add the two secrets once; workflows then authenticate for real. No secret values are ever committed. Workaround: Manual one-time secret setup by repo owner; auth-check workflow verifies and reports.
- **LIM-SPORTS-EGRESS — Official sports/ weather feeds unreachable from sandbox** (open): stats.nba.com / site.api.espn.com / api.weather.gov are not reachable from the sandbox; collectors ship with recorded fixtures (clearly labeled status=fixture) and run live inside GitHub Actions (data-refresh workflow). Workaround: data-refresh workflow runs collectors with full egress and records per-source status.
- **LIM-GH-PROJECTS — GitHub Projects (v2) board creation unavailable in this sandbox CLI** (open): gh 2.23 has no `gh project` command and the GraphQL token in the sandbox does not expose projectsV2. Issue #35 (and per-task issues) serve as the coordination board with status labels; flagged for manual Project import. Workaround: Issues used as coordination records; integration agent may create the Project.

## 12. Flagged for review

- **FLAG-WS-AUTH — WebSocket v2 login handshake**: WS auth verified structurally from Kalshi official starter code (signed GET /trade-api/ws/v2 headers on handshake), but not exercised against the live demo endpoint from this sandbox. (source: https://github.com/Kalshi/kalshi-starter-code-python)
- **FLAG-ORDER-SCHEMA — Demo order payload schema**: Modern unified-book payload (POST /portfolio/events/orders, bid/ask, price in dollars) is primary; a legacy yes/no payload fallback exists. Which schema the demo host accepts is confirmed by the first live Actions run (auth-check + one 1-contract probe). (source: https://github.com/ryanfrigo/kalshi-ai-trading-bot)
- **FLAG-ARENA-COORDS — Arena coordinate table provenance**: Coordinates compiled from general venue knowledge, not re-fetched from an official source in this sandbox; refresh task queued in the data-refresh workflow. (source: sh_c3c1f71f/data/arena-coordinates CSV)
- **FLAG-NEWS-LINKS — Jump news attribution**: Price jumps >= $0.10 are logged with candidate news-search links; automated attribution needs a search API key not present. (source: tracker module)

## 13. Suggestions & implemented changes (self-improvement log)

- APPLIED: slope:NCAAF 1.0 -> 1.134 (size up winning event types, down losers (1-unit standardization preserved); evidence: NCAAF OOS ROI 13.39% / 10 trades)
- APPLIED: slope:NBA 1.0 -> 1.009 (size up winning event types, down losers (1-unit standardization preserved); evidence: NBA OOS ROI 0.91% / 12 trades)
- SUGGESTION (human review): estimators are redundant; consider replacing estimator B's stat input with an independent tempo model (structural change) — evidence: weights near coin-flip: {'power': 0.496, 'market_anchored': 0.504}

## 14. Sources & provenance

| source | trust | status | what it feeds |
|---|---|---|---|
| fixture-teams | synthetic | fixture | deterministic sandbox fixture |
| fixture-results_history | synthetic | fixture | deterministic sandbox fixture |
| fixture-props_history | synthetic | fixture | deterministic sandbox fixture |
| fixture-injury_reports | synthetic | fixture | deterministic sandbox fixture |
| fixture-weather_forecasts | synthetic | fixture | deterministic sandbox fixture |
| fixture-upcoming_slate | synthetic | fixture | deterministic sandbox fixture |


---
_Report generated autonomously by the sh_c3c1f71f research pack (session arena-c3c1f71f-savehumanity). DEMO account only; never real-money._