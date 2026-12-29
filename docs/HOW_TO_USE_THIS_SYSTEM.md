# How to use this system

## 0. Safety first
Demo-only. The code rejects production Kalshi hosts, defaults to dry-run
orders, and never retries an order POST. Real-money trading is out of scope
by construction.

## 1. Run the offline proof (no keys, no network)
```bash
pip install -r requirements.txt
python3 -m savehumanity.pipeline --mode sample
python3 -m unittest discover -s tests -v
```
This runs the full loop on labelled **synthetic fixtures**: estimators,
gates, ledger, dry-run orders, settlement, analysis, reports, dashboard JSON.

## 2. Configure Kalshi demo credentials (for live mode)
1. Create a demo account at https://demo.kalshi.com and an API key
   (Ed25519 recommended; RSA also supported).
2. Locally: `export KALSHI_KEY_ID=...` and
   `export KALSHI_PRIVATE_KEY='-----BEGIN PRIVATE KEY-----...'`
3. In GitHub: repo **Settings → Secrets and variables → Actions** →
   `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY` (exact names the workflows use).
4. First run is always the **read-only auth check**:
   `python3 -m savehumanity.auth_check` or run the
   "Kalshi demo — read-only auth check" workflow manually.
5. Orders send only when `KALSHI_DEMO_LIVE=1` is *also* set. Without it,
   every order is built, logged, and returned as `DRY_RUN`.

## 3. Live collection run
```bash
python3 -m savehumanity.pipeline --mode live --tickers KXNBAGAME-26DEC31BOSNYK-BOS ...
```
Collects Kalshi demo public markets (price + epoch-second ticks), polls
configured tickers for the price-time tracker, fetches ESPN scoreboards and
the NBA injury PDF (set `NBA_INJURY_PDF_URL`), logs provenance for all of it.

## 4. View the dashboard
GitHub Pages serves `docs/` (enable Pages → deploy from branch → `/docs`, or
use the `pages.yml` workflow). Locally:
```bash
python3 -m http.server 8000 --bind 0.0.0.0 --directory docs
```
**Projection** surface = model probabilities safe to publish now.
**Bet** surface = only gate-passing decisions. They are separate UI regions
and separate JSON keys (`projection_surface` / `bet_surface_gated_only`);
the trade-analysis report is the primary content.

## 5. Schedules (GitHub Actions, `.github/workflows/`)
- `kalshi-demo-auth-check.yml` — manual, read-only first check.
- `refresh-official-data.yml` — schedule/standings/stats/injuries refresh,
  rebuild only after freshness+provenance gates pass (the pipeline enforces).
- `live-tracker.yml` — every 5–15 min poll configured tickers (cron
  best-effort; see limitations).
- `daily-slate.yml` — daily slate, simulations, gates, reports.
- `settle-and-report.yml` — settle from verified finals, regenerate reports.

## 6. Reading outputs
Start at `SUPREME_MASTER_RESEARCH_LINKS.md`. The main report is
`reports/<uid>__TRADE_ANALYSIS_STRATEGY_RESEARCH.md`. The flat trade log is
`data/<uid>__TRADE_LOG.csv`; the audit trail is `data/LEDGER.jsonl`.

**New (2026-12-29, session sh6cae3694) — the simple ROI front door:**
read `reports/ROI_ANALYSIS.md` first. It separates recorded demo PnL from
hold-to-settlement counterfactuals, staking-ladder replays, and model-implied
numbers (R1–R6), lists every settled signal ranked by realized ROI
(`data/signal_roi_rankings__sh6cae3694.csv`), and reproduces with one command:
`python3 -m savehumanity.roi_rank__sh6cae3694` (verify with `--check`; bash wrapper
`scripts/reproduce_roi.sh`; CI gate `roi-reproduce__sh6cae3694.yml`).
