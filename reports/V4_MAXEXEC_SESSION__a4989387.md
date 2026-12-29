# V4 MAX-EXEC SESSION LOG — a4989387 (2026-12-29)

Branch `arena/a4989387-savehumanity` (base `0138910`). Claim: GitHub issue
#300. Scope is deliberately disjoint from parallel claims #298 (union
resolutions / realized-ROI tournament) and #299 (settlement-consistency
audit): this session owns estimator-C backfill, the seed-slate simulation
sweep, the extended gate grid, open-trade MTM/exit replay, the jump study,
and the collector-gap quantification that both neighbours need.

## Live-source probes (this sandbox)

- `kalshi_demo_markets`: HTTP 0 (URLError, 0.032s) — https://external-api.demo.kalshi.co/trade-api/v2/markets?limit=1
- `espn_nba_scoreboard`: HTTP 0 (URLError, 0.037s) — https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard
- `nba_cdn_scoreboard`: HTTP 0 (URLError, 0.037s) — https://cdn.nba.com/static/json/liveData/scoreboard/todaysScoreboard_00.json
- `weather_gov_alerts`: HTTP 0 (URLError, 0.036s) — https://api.weather.gov/alerts/active?limit=1
- `github_api_repo`: HTTP 200 (ok, 0.42s) — https://api.github.com/repos/bendiggity33-byte/SaveHumanity

Sandbox egress reaches only github.com + package registries (documented
since L1); Kalshi demo / ESPN / NBA CDN / weather.gov return HTTP 000 from
here. Live collection + the read-only demo auth-check run in GitHub
Actions where the KALSHI_KEY_ID / KALSHI_PRIVATE_KEY secrets live:
Latest sanitized auth record in repo: authenticated=True at 2026-12-28T07:09:07Z (secrets_present=true, exchange_status_ok=True). Plus this session's Actions auth-check run 52434890086 completed SUCCESS.

## What ran

- Full pre-existing test suite: green before any change (107 test files).
- `savehumanity/v4_maxexec.py`: audit → estimator-C backfill analysis →
  simulation sweep + MC convergence + parlay probe → real-NBA A/C vs
  market → gate-pass analysis → extended grid → MTM/exit replay → jump
  study → resolution coverage. Read-only DB access (`mode=ro`).
- Outputs: TRADE_ANALYSIS_STRATEGY_RESEARCH__a4989387.md,
  STRATEGY_LEADERBOARD__a4989387.md, payload JSON + sims JSONL in data/,
  dashboard HTML in docs/.

## Headlines (see trade-analysis report for tables)

- Resolutions by category (leg-level YES rates reflect event structure): Other 47% YES (454 legs), Esports 36% YES (66 legs), Crypto 0% YES (46 legs).
- Extended grid eligible configs: 50; emitting replay admits 8 bets.
- Open-trade MTM: $+0.65 on $67.47 stake.

## Limitations carried (new)

- L-V4-1: settlement sweep does not persist usable pre-close prices
  (600 resolutions,
  3 usable) — blocks market
  calibration (R1).
- L-V4-2: estimator_c stored NULL on 56/56
  simulations despite the pipeline computing it — logging-path defect (R2).
- L-V4-3: ESPN team_stats games_played=82 (completed season) used as
  in-season prior in §4 of the report — direction-of-gap claims frozen.
- L-V4-4: signals×resolutions overlap = 0 — realized gate ROI still
  blocked; all grid ROI remains model-implied (R3).
