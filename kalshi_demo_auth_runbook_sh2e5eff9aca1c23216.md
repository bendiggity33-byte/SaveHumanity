# Kalshi DEMO Auth Runbook

1. Create/select a **demo** account key pair (Ed25519) at the Kalshi demo
   site. Never use production keys in this repository.
2. Add repo secrets (Settings → Secrets → Actions):
   - `KALSHI_KEY_ID` — the demo key id.
   - `KALSHI_PRIVATE_KEY` — the Ed25519 private key, PKCS#8 PEM
     (`-----BEGIN PRIVATE KEY----- …`). Base64-of-PEM also accepted.
3. Run Actions → "Kalshi Demo Auth Check (read-only)" → Run workflow.
   It first runs the unit tests (incl. RFC 8032 Ed25519 vectors), then
   `GET /portfolio/balance` + `GET /portfolio/positions` signed with
   `timestamp_ms + METHOD + path`. Output is uploaded as an artifact;
   the secret values are never printed.
4. Green check ⇒ enable live demo placement by keeping
   `KALSHI_TRADING_ENABLED=1` in `cycle.yml` (default). The code still
   refuses any non-demo base URL and any duplicate `client_order_id`.
5. Endpoints used: `https://external-api.demo.kalshi.co/trade-api/v2`
   (fallback `https://demo-api.kalshi.co/trade-api/v2`);
   WebSocket `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2`.
