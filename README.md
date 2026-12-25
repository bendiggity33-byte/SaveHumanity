# SaveHumanity

**A self-improving research & trading system** built on the Kalshi **demo** API —
two independent game simulators, ten validation gates per event (≥75% must pass),
a tamper-evident hash-chained ledger, 1-unit confidence betting, price-vs-time
tracking, weather-market research, and a projection/bet-split dashboard.

> Demo-only by construction: production Kalshi hosts are hard-rejected in code,
> orders are dry-run unless `KALSHI_DEMO_LIVE=1` with credentials, and order
> POSTs are never auto-retried (idempotency via deterministic `client_order_id`).

## Start here

1. **[SUPREME MASTER RESEARCH LINKS](SUPREME_MASTER_RESEARCH_LINKS.md)** — every file/report/dataset/workflow with unique IDs.
2. **[Hypothesis & scientific method](docs/USER_GUIDE_HYPOTHESIS_AND_SCIENTIFIC_METHOD.md)**
3. **[Gates & 1-unit betting](docs/UNIT_BETTING_AND_GATES.md)** · **[How to run](docs/HOW_TO_USE_THIS_SYSTEM.md)**
4. **[Limitations & review log](docs/LIMITATIONS_AND_REVIEW_LOG.md)**

## Quick start (offline proof, no keys)

```bash
pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 -m savehumanity.pipeline --mode sample
python3 -m http.server 8000 --bind 0.0.0.0 --directory docs   # dashboard
```

`--mode sample` runs the whole loop on clearly-labelled synthetic fixtures.
`--mode live` collects real provenance-stamped data (ESPN Tier B;
NWS/NBA/Kalshi Tier A), polls Kalshi demo tickers price-vs-time, and — only
with `KALSHI_DEMO_LIVE=1` plus secrets — sends demo orders.

## Kalshi demo credentials (GitHub Actions secrets)

Set repo secrets **`KALSHI_KEY_ID`** and **`KALSHI_PRIVATE_KEY`** (Ed25519 or
RSA PEM). First run is always the read-only check
(`python3 -m savehumanity.auth_check`, workflow
“Kalshi demo — read-only auth check”). Demo endpoints:
REST `https://external-api.demo.kalshi.co/trade-api/v2`,
WS `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2`.

## System at a glance

| Layer | Where |
|---|---|
| Estimator A (margin, pinned home-court, luck z) + B (possession/drive MC) | `savehumanity/models.py` |
| Player props, injuries→minutes→win-prob swings | `savehumanity/simulator.py` |
| Ten gates, ≥75% rule, G10 hard block | `savehumanity/gates.py` |
| 1-unit sizing, quarter-Kelly cap, 9-of-10 parlays (copula rho vs naive) | `savehumanity/strategies.py`, `models.price_parlay_copula` |
| Kalshi demo REST client (V2 orders), auth | `savehumanity/kalshi_client.py`, `signing.py` |
| Tamper-evident ledger, pick publish/verify, dedupe | `savehumanity/ledger.py` |
| Collectors: ESPN, NBA injury PDFs+diff, NWS, results feed, arena travel/rest | `savehumanity/collectors.py` |
| Price×time tracker, ≥$0.10 jump news | `savehumanity/tracking.py` |
| Weather forecast-vs-actual-vs-price study | `savehumanity/weather.py` |
| ROI/correlations/suggestions self-improvement loop | `savehumanity/analysis.py` |
| Reports + dashboard JSON + master links | `savehumanity/reports.py` |
| End-to-end pipeline (sample & live) | `savehumanity/pipeline.py` |
| Schedules (auth check, daily slate, live tracker, refresh, settle, Pages) | `.github/workflows/` |

Universe: NBA, NFL, NCAA football, NCAA M/W basketball (games + player props),
plus Kalshi weather, culture, crypto, elections/politics, tech/science,
mentions, economics, commodities, finance, companies and perps-style series
via the price-time tracker.

## Honest status

Built and verified offline end-to-end (tests + sample pipeline). Live order
execution requires the demo secrets above; until then the system logs the
limitation and keeps working in read-only/dry-run mode — see the
[Limitations log](docs/LIMITATIONS_AND_REVIEW_LOG.md). Nothing is claimed
verified without an official-source provenance record.
