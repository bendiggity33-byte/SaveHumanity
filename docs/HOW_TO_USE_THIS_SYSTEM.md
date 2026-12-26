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

| Question you are asking | Where the answer lives |
|---|---|
| Did the bets make or lose money? | `TRADE_ANALYSIS_STRATEGY_RESEARCH.md` → *Realized performance* (resolved only: exits **and** expiry settlements; synthetic `SEED`/`SYN` rows excluded). |
| Are the stored price moves real ticks? | Same report → *Quote quality* (`ok` / `stale_reference_no_quote` / `empty_book_artifact`) and the headline verified-move count in `PRICE_TIME_RESEARCH.md`. |
| Does price follow the model over time? | `PRICE_TIME_RESEARCH.md` → *Does price converge…* and *Does the market drift toward the model…* (`time_edge.py`). Both are honest nulls at the current sample; do not pre-register a drift strategy on them. |
| Would holding have beaten the exit rules? | *Exit counterfactual* section, priced against verified finals / Kalshi resolutions. Provisional until n≥10 measured. |
| Did weather surprises move contracts? | `WEATHER_RESEARCH.md` → *Actual observations → the "unexpected weather" leg* (populated by `weather.ingest_nws_actuals` on live runs). |
| What should change next, and why? | `SUGGESTIONS_AND_CHANGES.md` — each suggestion quotes the measured number that triggered it; nothing is auto-applied. |

## 7. Operating the data (retention, closeout, registry)

**Tick retention.** Ticks grow ~150k/day on a full market sweep. After each
cycle `retention.apply_retention` keeps the newest `keep_ticks_per_ticker`
(default 200) two-sided ticks plus `keep_unquoted_ticks_per_ticker` (default 3)
empty-book ticks per ticker, and writes a SHA-256 manifest of exactly which
`ticker|ts|mid` lines were dropped onto the hash-chained ledger
(`tick_retention` entry). Dry run first:

```bash
python3 -c "from savehumanity.retention import plan_retention; \
from savehumanity.db import connect; \
print(plan_retention(connect('data/savehumanity.db')))"
```

Override with `SH_KEEP_TICKS_PER_TICKER` / `SH_KEEP_UNQUOTED_TICKS_PER_TICKER`.
Never delete legacy `price_moves` rows: they are the audit evidence for the
artifact-vs-verified counts.

**Exchange closeout.** Positions with no verified final are closed out from
Kalshi's own resolution of the exact ticker under frozen policy
`SH-SETTLE-POLICY-002-kalshi-resolution-closeout-v1`. Frozen pre-registrations
cannot be edited — any change means a new id (`-003`).

**Registry last.** `file_registry.json` must be regenerated *after* every other
write or `test_file_registry_parses_is_relative_and_current` fails:
```bash
python3 -c "from pathlib import Path; from savehumanity.ids import write_registry; \
print(write_registry(Path('.'))['count'])"
python3 scripts/build_master_links.py   # refresh the link index
python3 -c "from pathlib import Path; from savehumanity.ids import write_registry; \
write_registry(Path('.'))"              # registry must be the LAST write
```

**One scheduled workflow.** `4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml`
is the only scheduled canonical cycle; do not add new schedules (see
`.github/workflows/` headers and `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
