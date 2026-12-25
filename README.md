# file-uid: f2d81a7bcf415bd0 (over content excluding this line; see FILE_IDENTIFIERS.json)
# SaveHumanity — Self-Improving Research & Demo-Trading System

End-to-end autonomous research system for sports + Kalshi **demo** markets:
official data collection with provenance → full-game/prop simulation → two
independent estimators (disagreement = headline confidence) → ten validation
gates (≥75% to trade) → standardized 1-unit sizing → tamper-evident sealed
ledger → settlement from verified official finals → trade-analysis report →
self-improvement loop that retires weak strategies and logs every change.

**Demo only.** Real-money trading is refused in code (any non-`demo.kalshi.co`
host is rejected). Paper/mock fills are labelled everywhere.

## Start here
- [`SUPREME_MASTER_RESEARCH_LINKS.md`](SUPREME_MASTER_RESEARCH_LINKS.md) — every resource, linked.
- [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) — hypothesis, scientific method, falsification criteria.
- [`docs/LIMITATIONS_AND_FLAGGED_REVIEW.md`](docs/LIMITATIONS_AND_FLAGGED_REVIEW.md) — limitations & flagged items (read this before trusting any number).
- `site/index.html` — dashboard (projection surface) · `site/bet.html` — gated bet surface · `reports/LATEST.txt` — latest trade-analysis report.

## Quick start (offline, bundled sample data)
```bash
python3 -m venv .venv && .venv/bin/pip install pytest cryptography pypdf
.venv/bin/python -m pytest tests/ -q
PYTHONPATH=. .venv/bin/python -m savehumanity.pipeline run --fixture
.venv/bin/python -m savehumanity.pipeline verify-ledger
python3 -m http.server 8000 --directory site   # dashboard
```
The fixture run is a **code-path verification on labelled sample data**
(`BUNDLED_SAMPLE_NOT_OFFICIAL`): gate-passing decisions are recorded as
PAPER, and the BET surface intentionally stays empty.

## Live mode (GitHub Actions)
1. Repo owner adds `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY` (Kalshi **demo**
   Ed25519 key) under Settings → Secrets → Actions. Never commit keys.
2. Run **Kalshi Demo Auth Check** (read-only balance probe) — must pass first.
3. **Refresh Official Data** fetches the NBA schedule + injury PDFs
   (provenance-stamped, diffed), rebuilds the dashboard only after
   freshness/provenance gates pass, and commits artifacts.
4. **Live Price Tracker** polls demo markets every 10 min into
   `data/price_ticks.jsonl` (price as a function of time; ≥$0.10 jumps get
   news links on the Markets page).

See `docs/LIMITATIONS_AND_FLAGGED_REVIEW.md` for what live mode still needs
(official team-stat enrichment is the main pending integration).

## System map (`savehumanity/`)
| Module | Role |
|---|---|
| `kalshi_client.py` + `ed25519_sign.py` | Demo-only signed REST client (pure-Python Ed25519, RFC 8032-verified), V2 orders, WS handshake builder |
| `sports_data.py` | Official adapters + provenance envelopes (NBA CDN schedule, injury PDFs, team stats, finals validation) |
| `simulation.py` | Full-game Monte Carlo, player props, injury minutes redistribution, in-game WP, injury swing |
| `estimators.py` | Estimator A (ratings) vs B (tempo/split); disagreement headline; market-anchored blend by OOS log-loss |
| `gates.py` | G01–G10 validation gates; ≥75% + no hard fail + positive edge |
| `sizing.py` | 1-unit confidence system (1% bankroll/unit, half-Kelly × confidence, ≤3 units) |
| `journal.py` | SQLite audit trail: every decision (incl. rejections), duplicate-proof orders, ticks, settlements |
| `ledger.py` | Tamper-evident hash chain; picks published pre-tip, verified post-settlement |
| `preregistration.py` + `strategies.py` | Frozen, hashed strategy specs (signal/thresholds/universe/settlement rule) |
| `backtest.py` | Walk-forward OOS scoring, luck z-scores, measured home-win-rate pinning, rest/travel |
| `parlay.py` | 9-of-10 prop selector; measured-rho copula price **and** naive product printed |
| `weather.py` | KXHIGH*/KXLOW* forecast-revision → price transmission analysis |
| `tracker.py` | Price×time series, ≥$0.10 jump detection with news links, resolution tracking |
| `reports.py` | TRADE ANALYSIS & STRATEGY RESEARCH report (rankings, ROI, correlations, questions) |
| `dashboard.py` | Static Pages site: projection vs bet surfaces, never mixed |
| `self_improve.py` | Scorecards → retire/demote/review suggestions (logged, hashed) |
| `pipeline.py` | End-to-end CLI: `run`, `settle`, `auth-check`, `track`, `verify-ledger` |

## Coordination
Two sessions built in parallel on separate branches (Issues #1 and #3).
Neither is canonical until an integration agent reconciles them —
see [`docs/GITHUB_COORDINATION.md`](docs/GITHUB_COORDINATION.md).
