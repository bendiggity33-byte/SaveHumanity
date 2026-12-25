# Kalshi Demo API Runbook

- REST base (primary): `https://external-api.demo.kalshi.co/trade-api/v2`
- REST base (alt): `https://demo-api.kalshi.co/trade-api/v2`
- WebSocket: `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2`
- **Demo only. The client refuses any non-demo host in code.**

## Authentication (read-only check FIRST)
Secrets (GitHub Actions): `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY` (Ed25519 or RSA PEM).
Headers: `KALSHI-ACCESS-KEY-ID`, `KALSHI-ACCESS-TIMESTAMP` (ms),
`KALSHI-ACCESS-SIGNATURE` = base64(sign(`timestamp+METHOD+path`)).
Workflow `kalshi_demo_auth_check` performs **only** `GET /portfolio/balance`.
Do not enable `--execute-demo` until that check passes in Actions.

## Order safety
- Deterministic `client_order_id` = uuid5(signal_key) ⇒ retries/duplicates are
  refused by the dedupe store before sending.
- Orders only from the BET surface (≥75% gates, no hard veto, preregistration
  hash OK, ≤1 unit). Default pipeline mode is dry-run/paper.
- Every order attempt (sent or refused) lands in the audit log + trade report.

## Series tracked (starting tickers, verify per run)
Sports: KXNBAGAME, KXNFLGAME, KXNCAAMBGAME, KXNCAAWBGAME, KXNCAAFGAME ·
Weather: KXHIGH… · Crypto: KXBTC · Politics/elections: KXPRES · Economics:
KXFED · Finance: KXINX · Commodities: KXWTI · Tech/science: KXAI · Culture:
KXOSCARS · Mentions: KXMENTION · Companies: KXEPS · Invest: KXSP500 · Perps:
KXBTCPERP. Full list + fallbacks: `SERIES` in `src/pipeline__*.py`.
