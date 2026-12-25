# SaveHumanity — Self-Improving Research & Demo-Trading System

**Kalshi DEMO account only. Never real money.** Autonomous research system: official-source data
refresh → freshness/provenance gates → two independent game estimators (disagreement is the headline
confidence signal) → market-anchored blend → **10 validation gates per event** (trade only at ≥75%
pass **and** all hard gates) → standardized **1-unit confidence staking** → tamper-evident sealed
ledger (hash published before tip) → settlement only from verified official finals → ranked trade
analysis, ROI/correlation, limitations, and performance questions.

Coverage: NBA, NFL, NCAA football, NCAA women's & men's basketball; Kalshi weather, culture, crypto,
elections, politics, tech/science, mentions, economics, commodities, finance, companies, perps, invest.

## Quick start
```bash
pip install cryptography pytest   # stdlib otherwise; cryptography only for Kalshi signing
python scripts/auth_check.py      # read-only demo auth check (safe; reports if secrets absent)
python scripts/run_pipeline.py --mode synthetic   # full offline end-to-end cycle + reports/dashboard
python -m pytest tests -q
```
Live demo trading (optional, off by default): set repo secrets `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY`
(demo Ed25519) and `KALSHI_ALLOW_DEMO_TRADES=1`. The pipeline still requires gates ≥75%, a real market
ticker, dedupe via deterministic client_order_id, and heat caps before any order; otherwise trades are
labelled `paper` (never misrepresented as fills).

## Hypothesis & method
H: full-game simulation results can justify positions across Kalshi sports markets. Tested by:
pre-registered strategies (frozen files in `strategies/`), walk-forward out-of-sample log-loss for
Estimator A (efficiency), Estimator B (Elo/logit, home advantage pinned to measured home-win rate),
their blend, the market, and the market-anchored blend; luck z-scores; rest/B2B/3-in-4 + travel from
the official schedule and arena table; injury-minute redistribution in props; Gaussian-copula parlay
pricing with measured rho (naive product printed alongside); price–time series in epoch seconds with
≥$0.10 jump flags and news-search links; weather forecast-revision vs price analysis (NWS official).

## Layout
- `src/savehumanity/` — config, Kalshi demo client (Ed25519/RSA signing, read/trade host routing),
  simulation, strategy/gates, ledger, data feeds (ESPN, NBA injury PDFs, NBA stat pages), weather,
  analysis, pipeline, reports/dashboard.
- `scripts/` — `run_pipeline.py`, `auth_check.py`, `file_identifiers.py`.
- `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` — every trade & rejection with reasoning, ranked tables, questions.
- `docs/` — dashboard (`index.html` → GitHub Pages), `LIMITATIONS.md`, `SUGGESTIONS.md`, `GITHUB_PROJECT.md`, `FILE_IDENTIFIERS.md`.
- `SUPREME MASTER RESEARCH LINKS.md` — master index of every file with GitHub links.
- `.github/workflows/` — scheduled demo pipeline (auth check first) + Pages deploy.

## Limitations
See `docs/LIMITATIONS.md` (flagged for manual review). Headlines: this sandbox cannot reach
Kalshi/ESPN/NBA (egress allowlist) — live collection runs in GitHub Actions; demo secrets must be set
on the repo; ESPN API is unofficial; arena coords and the Kalshi order-path variant need verification.
