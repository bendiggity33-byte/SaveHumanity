# 08 — Kalshi demo API (as implemented)

**Hosts (demo only — production hosts are hard-refused in code):**
- REST: `https://external-api.demo.kalshi.co/trade-api/v2` (alt: `https://demo-api.kalshi.co/trade-api/v2`)
- WS: `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2` (alt: `wss://demo-api.kalshi.co/trade-api/ws/v2`)
- Docs: https://docs.kalshi.com (API Keys / Quick Start pages consulted 2026-12-25)

**Authentication (Ed25519 default; RSA-2048 also supported):**
Headers `KALSHI-ACCESS-KEY`, `KALSHI-ACCESS-TIMESTAMP` (ms), `KALSHI-ACCESS-SIGNATURE` (base64).
Signed string = `timestamp + METHOD + path` where path includes `/trade-api/v2`
and **excludes the query string**. Ed25519 signs the string directly; RSA uses
PSS/SHA-256/MGF1-SHA256/salt=32. Timestamp must be within ±30s of Kalshi's clock.
Implemented in `src/savehumanity_ea3c7a92/kalshi_client.py:sign_request` — cryptography
preferred, openssl CLI fallback (Ed25519 fallback unit-tested with a throwaway key).
Key type is detected from the parsed key, never from the PEM header.

**Secrets (GitHub Actions):** `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY` (PEM; `\n`-escaped accepted).
Demo keys are separate from production keys. First workflow run is read-only:
`GET /portfolio/balance` (`--auth-check`) — no order is attempted until that is green.

**Reads used:** `/exchange/status`, `/series/{ticker}`, `/markets`, `/markets/{ticker}`,
`/markets/{ticker}/orderbook`, `/events`, candlesticks. Public market data needs no auth.
Prices are dollar strings (`yes_bid_dollars` …), counts `*_fp` strings (post-2026 format).

**Orders (V2):** `POST /portfolio/events/orders` with
`{ticker, side yes|no, count, price, time_in_force, client_order_id, self_trade_prevention_type}`.
Legacy `/portfolio/orders` was switched off in 2026 per public docs — flagged
VERIFY_LIVE in docs/13 until the first authenticated demo send confirms the payload.
`client_order_id` is stable/idempotent: pipeline checks the local ledger for
duplicates first (gate G10); client generates a deterministic UUIDv5 if none given.
Dry-run is the default; a live send additionally requires `ENABLE_LIVE_DEMO=1`.

**Series universe seeded in `config.py`** (sports incl. NBA/NFL/NCAA props,
weather, crypto, econ, politics/elections, finance, commodities, tech/science,
culture/mentions, invest/perps) — live discovery via `GET /series` is source of truth.
