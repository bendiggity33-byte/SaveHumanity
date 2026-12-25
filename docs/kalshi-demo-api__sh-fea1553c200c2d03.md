# Kalshi DEMO API guide (this project)

**Demo only — real-money trading is never enabled.** Hosts are hard-allow-listed to demo; a non-demo host raises in `KalshiDemoClient.__post_init__`.

| Surface | URL |
|---|---|
| REST (primary) | `https://external-api.demo.kalshi.co/trade-api/v2` |
| REST (alt) | `https://demo-api.kalshi.co/trade-api/v2` |
| WebSocket (primary) | `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2` |
| WebSocket (alt) | `wss://demo-api.kalshi.co/trade-api/ws/v2` |

## Authentication (Ed25519)
- Secrets: `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY` (GitHub Actions secrets; locally env vars). Key type: **Ed25519** (create on the demo site profile).
- Signing string: `timestamp_ms + METHOD.upper() + path` (path excludes query), signature = Ed25519(seed, message), headers `KALSHI-ACCESS-KEY-ID/-TIMESTAMP/-SIGNATURE`.
- Implemented in pure Python (RFC 8032), verified against the RFC test vector in unit tests. Private keys may be raw seed (base64), 64-byte expanded, or PEM (PKCS8 header stripped).

## Runbook order (every workflow)
1. `cli auth-check` — **read-only** `GET /portfolio/balance`. If it fails: log, continue paper/offline work, never skip to orders.
2. Public market reads (`GET /markets`, `/markets/{ticker}`) for price-time tracking.
3. Orders only via `cli run-cycle --live-demo` when auth just passed, provenance is official (sample data hard-blocked), gates ≥75%, and `client_order_id` is the deterministic idempotency key (duplicate retries rejected by gate 10 + exchange key).

## Category universe tracked
Sports props/full-game (NBA, NFL, NCAA football, NCAA M/W basketball), weather, culture, crypto, elections, politics, tech & science, mentions, economics, commodities, finance, companies, perps, invest — via demo `/markets` series polling in `track-prices__sh-c381cb03ea3d645f.py` (extend WATCHLIST per series) and the WS subscription documented in `kalshi.py:ws_subscribe_hint`.
