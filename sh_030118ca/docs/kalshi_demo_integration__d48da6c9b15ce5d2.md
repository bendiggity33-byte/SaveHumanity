# sh_030118ca — Kalshi demo integration (verified)

**Session:** arena-030118ca-savehumanity · **Sources:** docs.kalshi.com (API Keys / API Environments / Demo Environment / Authenticated Requests) — fetched 2026-12-25 (UTC)

## Verified endpoints (demo)
| Surface | Endpoint | Notes |
|---------|----------|-------|
| REST reads (GET) | `https://external-api-read.demo.kalshi.co/trade-api/v2` | reads go here (incl. authenticated account reads) |
| REST writes (POST/PUT/DELETE) | `https://external-api.demo.kalshi.co/trade-api/v2` | orders and changes only |
| Legacy shared (compat) | `https://demo-api.kalshi.co/trade-api/v2` | per compatibility note |
| WebSocket demo | `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2` | legacy: `wss://demo-api.kalshi.co/trade-api/ws/v2` |

Reference: https://docs.kalshi.com/getting_started/api_environments · https://docs.kalshi.com/getting_started/demo_env

## Signing (Ed25519)
Per docs.kalshi.com (getting_started/api_keys, quick_start_authenticated_requests):
- Auth is asymmetric: sign each request with the private key, verified against the registered public key.
- Recommended key type: **Ed25519 (RFC 8032)** (64-byte signature, PKCS#8 PEM `BEGIN PRIVATE KEY`).
- **Headers**: `KALSHI-ACCESS-KEY` (Key ID), `KALSHI-ACCESS-TIMESTAMP` (**milliseconds**), `KALSHI-ACCESS-SIGNATURE` (base64).
- **Signature**: base64( Ed25519( `{timestamp_ms}{HTTP_METHOD}{full_path}` ) ) — path **without** query string.
- 30-second clock window (header_timestamp_expired) — create timestamp just before send, keep clock synced.
- Path signing example: `/trade-api/v2/portfolio/orders?limit=5` → sign `/trade-api/v2/portfolio/orders`.

Reference: https://docs.kalshi.com/getting_started/quick_start_authenticated_requests

## Read-only auth-check design (first run: before any trade)
- **Public**: `GET /trade-api/v2/exchange/status` on the read host (no auth) — connectivity probe.
- **Signed balance read**: `GET /trade-api/v2/portfolio/balance` on the read host — only if a complete credential pair is present.
- **No order path exists anywhere in this code.** Exit 0 = OK / NOT_CONFIGURED; exit 2 = AUTH_FAIL; exit 3 = NETWORK_FAILURE.
- This is exactly what `.github/workflows/sh_030118ca_read_only_auth_check.yml` does (manual + branch-push, `permissions: contents: read`, no schedule).

Reference: https://docs.kalshi.com/api-reference/portfolio/get-balance (balance read)

## Secrets (GitHub Actions)
- The workflow consumes `KALSHI_KEY_ID` and `KALSHI_PRIVATE_KEY` **GitHub Actions secrets** (Ed25519 `PRIVATE KEY` PEM).
- **This session cannot read the secrets.** `gh secret list` returns 403 ("Resource not accessible by integration") — see `docs/limitations_log__d6eb2bd909e42f47.md`.
- The workflow **never commits** key material. Tests in `sh_030118ca/tests/` use locally generated keys (never real secrets).

## Credentials & data hygiene rules
- Demo and production environments are **separate**; demo keys only work on demo hosts.
- No trade endpoint is reachable from any of this session's code.
- Public exchange status + balance reads are the only endpoints called.
- Private reads still require the same signing (see table).

## Limitations (manual review)
- Secrets presence cannot be verified from the sandbox → auth PASSED state is proven only by the workflow run (GitHub Actions), NOT by a local probe.
