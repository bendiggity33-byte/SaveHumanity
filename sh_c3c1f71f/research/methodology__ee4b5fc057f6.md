# Methodology — sh_c3c1f71f research & trading pack

**Session:** arena-c3c1f71f-savehumanity · **Scope:** `sh_c3c1f71f/` (isolated, non-overlapping)

## 1. Data layer (provenance-first)

- **Official-source catalog** (`sportsdata.OFFICIAL_SOURCES`): every input is
  fetched (Actions) or loaded from labeled fixtures (sandbox) with a
  `SourceRecord` — id, url, timestamp, trust tier (official-league /
  official-weather / secondary-provider / exchange / synthetic), status
  (ok / failed / fixture).
- **Freshness gate:** live inputs older than their per-type limit fail the
  data-freshness gate; the pipeline logs and continues other work.
- **Results feed:** one row per game (date, teams, final score, quarter
  scores), settled only from verified finals; the official feed overrides
  the exchange display when both exist (date-matched, never name-matched).
- **Injuries:** every report stored with report + retrieval timestamps;
  consecutive reports diffed; OUT changes map to minutes factors and rating
  adjustments feeding the simulator; revision banner visible on the injuries
  surface.

## 2. Estimators (two independent, disagreement as headline)

- **A — power:** EWMA margin ratings from verified results; schedule context
  (rest days, back-to-back, 3-in-4, travel km via the arena-coordinate
  table); **home advantage pinned** to the measured home-win rate converted
  to points via the margin sigma (never fitted).
- **B — market-anchored:** de-vigged market midpoint prior + bounded
  tempo-free stat adjustment (weight 0.045) — independent of A's ratings.
- **Headline = |A − B|** (primary confidence signal). The log-loss-weighted
  blend is published underneath, never as the headline.
- Luck audit: per-team win z-scores; strategies leaning on a team outside
  |z| ≤ 2 are refused publication.

## 3. Simulation

Possession-based Monte Carlo for basketball (pace × blended offensive /
defensive efficiency per side, league score sd, injury rating adjustments);
margin-normal model for football. Player props: Normal draws with 60/40
season/career blend and injury minutes factors. Weather: forecast
distribution with measured bias correction; analytic cross-check printed.
Every sim records n_sims + seed (sample-size gate).

## 4. Validation gates (up to 10 per event; ≥ 75% pass rule)

Per event type (`config/gates-*.json`): data freshness, provenance
(critical), estimator agreement, positive EV after fees, price band,
liquidity spread, OOS calibration, sample size, injury stability, risk
limits (critical); weather swaps injury-stability for a forecast-revision
bound; generic adds signal-stability. A trade requires pass ratio ≥ 0.75
**and** all critical gates green. Every gate result carries evidence +
human-readable reasoning, which becomes the trade report's reasoning
narrative and the self-improvement loop's input.

## 5. Sizing — standardized 1-unit confidence value betting

`units = clamp(conf_scale · edge_scale · slope, 0.25, 2.0)` with
`conf_scale = (p−0.50)/0.10`, `edge_scale = edge_c/5`, slope per event type
calibrated from OOS ROI (bounded [0.5, 1.5], updated only by the logged
self-improvement loop). 1 unit = $25 demo at baseline (p 0.60, 5c edge).
Contracts = `unit_dollars·units / price`. Caps: max 2 units, 200 contracts,
25 open positions, $150 daily loss, duplicate-position guard (idempotent
client_order_id + per-day registry).

## 6. Execution & ledger (demo only)

Sequencing per pick: gates → sizing → risk → **seal pick in the
hash-chained ledger BEFORE placing the order** → place limit order (modern
bid/ask unified-book payload, legacy fallback) → record order + fill.
Settlement: exchange status + official feed cross-verification (date
matched); realized P&L written to ledger + portfolio; chain verified each
cycle; settlement stamp visible on the dashboard.

## 7. Research surfaces

- **Projection surface** (safe to publish): estimates, disagreement,
  simulations, weather fair values, parlays.
- **Bet surface** (gated): trades, reasoning, ledger, ROI, limitations,
  flagged items. The two are separate documents and never mixed.
- **TRADE ANALYSIS & STRATEGY RESEARCH** report: the main focus — every
  trade with entry/exit reasoning, rejections with concerns, ranking tables
  (best trades, event types), correlations, weather deep-dive, time×price
  findings, parlays (rho vs naive), luck z-scores, questions to answer,
  limitations, flagged-for-review, suggestions & changes log.

## 8. Self-improvement loop

Measure (gate pass rates, per-league OOS Brier/ROI, calibration drift) →
propose bounded changes with evidence → test against the OOS objective →
apply within preregistered bounds (overrides file + hash-chained changelog)
or reject; structural ideas remain suggestions for human review; strategies
with persistently negative OOS ROI over ≥ 30 trades are flagged deprecated,
never silently deleted.

## 9. Weather research focus

Forecast-revision series per city (t−48h/24h/12h), observed highs, market
price series; measured forecast bias (model − observed) corrects fair
value; underreaction metric = fair-value shift vs realized market move
around each revision (mean + correlation). Jumps ≥ $0.10 logged with news
links for attribution. Lessons distilled per run into report §7.
