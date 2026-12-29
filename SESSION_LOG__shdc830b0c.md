# Session sh_dc830b0c — Kalshi GitHub 4.0 (2026-12-29)

Branch `arena/dc830b0c-savehumanity` from main `013891099f5f`. Directive:
maximize data collection / simulations / gate-configuration testing across
sports + weather, culture, elections/politics, mentions, crypto, economics,
finance, commodities, companies, tech. Autonomous; no user input awaited.

## Baseline verified (not assumed)
- Full test suite green before changes (pytest, all collected tests pass).
- Canonical DB: 37,472 markets, 39,966 price ticks, 600 resolutions,
  243 signals, 19 demo trades (2 settled/closed, PnL −$0.59, ROI −12.2%),
  weather_revisions 18 (all seed ticker), weather_actuals 0.
- Sandbox egress allows only github/npm/pypi: Kalshi demo, NWS, Open-Meteo,
  ESPN curl probes all fail SSL connect (verified 2026-12-29). Live
  collection therefore runs in GitHub Actions only; this session maximizes
  verified stored-data analysis and adds the weekly collector workflow.
- `pipeline --mode auth-check` (no secrets in sandbox) correctly reports
  unauthenticated; mock pipeline verified end-to-end on a DB copy in /tmp
  (canonical DB untouched by mock run).

## Built
1. `savehumanity/category_models.py` — per-family estimator pairs with
   disagreement-as-confidence, provenance evidence, no-fabrication NAs:
   weather forecast-distribution (tight/wide sigma), price-dynamics
   (drift vs mean-reversion MC to close), poll (tight/wide sd),
   base-rate (series vs category Laplace from `market_resolutions`).
2. `savehumanity/category_research.py` — coverage audit per category,
   research-only projections through the canonical 10-gate market profile
   (`execution_ready=False` ⇒ REJECT by construction; counterfactual
   execution-ready column labelled model-implied), walk-forward
   price-dynamics backtest vs persistence/window-mean, gate-count sweep
   5..10/10, deduped signal emission (never trades).
3. Frozen pre-registrations `strategies_prereg/PREREG_SH-CAT-004..009`
   (+ sha256 sidecars, hash-verified in tests): weather, crypto,
   finance/commodities/companies/tech, economics, politics-poll,
   culture/mentions base-rate. 1-unit staking, ≥75% gates, hard gates.
4. Daily-rain weather title parser (`Will it rain in X on <date>?`) —
   35 live KXRAINSHARD2 markets previously unparsed.
5. Weekly Actions workflow `.github/workflows/category-research__shdc830b0c.yml`
   (auth-check → collect → category research → leaderboard/tournament →
   tests → commit-back). No existing workflow deleted.
6. Tests `tests/test_category_models__shdc830b0c.py` (7 tests): estimator
   math, missing-input NAs, research-runner never-BET/no-trades invariant,
   dedupe, prereg hash freeze, sweep/coverage shapes.

## Key empirical findings (stored DB, 2026-12-29)
- **Dead books dominate non-sports:** live-book fraction Crypto 1/3822,
  Economics 1/1070, Culture 0/336, Weather 36/687, Finance 99/2792 (mostly
  ~95¢-spread strike ladders). LIQUIDITY correctly rejects these.
- **Zero category projections emitted:** 112 live price-dynamics candidates
  all below tick minima (Finance live = 7 ticks each), 36 live weather
  markets with no forecast revisions (seed-only), 6 politics with no poll
  feed, 6 mentions with no settlements. Counted as skip reasons in
  `reports/CATEGORY_RESEARCH__sh-dc830b0c.md`, never papered over.
- **Walk-forward (terminal observed price, not settlement):** v1 drift MAE
  0.355 → logit/SE-shrunk fix 0.097 (NBA); persistence 0.048, window-mean
  0.047, mean-reversion B 0.046, blend 0.070 (n=21 tickers). Verdict:
  blend still loses to persistence ⇒ research-only; B-only candidate = S38.
- **Resolutions gap:** 600 stored, only 2 with ticks ⇒ settlement-joined
  category ROI not estimable without lookahead (flagged L-CAT-2).
- **Realized demo ROI unchanged:** leaderboard refreshed — SH-STRAT-005-v1
  PROVISIONAL 2 settled, −12.2% ROI, t=−0.309; all strategies PROVISIONAL
  (<30 settled). Gate tournament refreshed (432-config space in
  `reports/STRATEGY_LEADERBOARD__sh4b843912.md`).

## Refreshed artifacts
`reports/STRATEGY_LEADERBOARD.md`, tournament MD/JSON, all generated
reports (`TRADE_ANALYSIS_STRATEGY_RESEARCH.md`, `PRICE_TIME_RESEARCH.md`
(4,244 ≥$0.10 moves logged), `WEATHER_RESEARCH.md`, …) via
`reports.generate_all_reports` — note: the generator's snapshot-retention
pruning deleted aged snapshot copies (git history preserves them; code
behavior unchanged). `data/category_research__sh-dc830b0c.json` payload.

## Checkpoint / next session (highest priority first)
1. Merge branch; let Actions run auth-check + collect + category-research
   weekly to accumulate ≥20 pre-close ticks/ticker, live weather revisions
   (Open-Meteo incl. precip probability), and poll ingestion (S39–S41).
2. Owner decision L-CAT-1: category gate-profile roster for single-leg
   contracts before any category BET eligibility.
3. Freeze + OOS-test mean-reversion-only candidate S38; re-run walk-forward
   per category on accumulated ticks; only then revisit emitting.
4. Settlement-joined backtest once resolutions∩ticks coverage grows (L-CAT-2).
