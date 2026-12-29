# Session checkpoint — arena/455654d5-savehumanity

Date: 2026-12-29 (UTC)
Branch: `arena/455654d5-savehumanity`
Base: `013891099f5f35b22238417342eac4e5cc3d3cc1`

## Implemented in this continuation

- Added explicit Kalshi DEMO REST routing: public and authenticated GETs use
  `https://external-api-read.demo.kalshi.co/trade-api/v2`; mutations use
  `https://external-api.demo.kalshi.co/trade-api/v2`. The shared
  `https://demo-api.kalshi.co/trade-api/v2` host remains an explicit
  compatibility option. Writes to the read-only host are rejected.
- Preserved the `/trade-api/v2` signing prefix, query stripping for signatures,
  URL-encoded cursors, Ed25519/RSA/ECDSA signing, GET retry limits, and the
  no-automatic-POST-retry/idempotency rule.
- Revalidated every routing field at request and order boundaries; production,
  lookalike, credentialed, non-HTTPS, wrong-path, and read-host write targets
  fail closed.
- Repaired `savehumanity.auth_check` to use the canonical client. It is
  read-only, makes no request without credentials, and emits sanitized errors
  and non-sensitive schema keys rather than balance values or credentials.
- Updated canonical market provenance to name the actual read host, allowed
  old/shared demo provenance batches, migrated the settled-history public
  collector, and updated active hard-coded read probes in workflows.
- Made the Kalshi 4.0 collector attempt public reads without credentials and
  keep signed balance collection optional and sanitized.

## Offline verification

- `.venv/bin/python -m pytest tests/ -q` — exit 0; full suite passed in
  approximately 120 seconds.
- `tests/test_canonical_read_routing.py` — 15 focused tests passed, covering
  split routing, signing, query/cursor handling, demo guards, migration,
  idempotency-compatible mock order behavior, sanitized auth, public
  collection, and provenance.
- `git diff --check` and Python compilation passed.

## Read-only network verification (not an authenticated check)

At `2026-12-29T02:49:44Z`, Arena `fetch_page` successfully retrieved the public
unsigned GET
`https://external-api-read.demo.kalshi.co/trade-api/v2/exchange/status`.
The response reported `exchange_active=true` and `trading_active=true`.
Public unsigned market reads with `limit=1&mve_filter=exclude` also returned a
`markets` array and cursor for each of `KXNBAGAME`, `KXNFLGAME`, `KXNCAAFGAME`,
`KXNCAAMBGAME`, and `KXNCAAWBGAME` on the same read host. These were endpoint
availability checks only: raw payloads were not persisted, no canonical DB
ingestion was performed, and no market statistic or settlement was inferred.

Direct sandbox `urllib` egress to the same host still failed with TLS EOF, so
this does not prove that the local pipeline transport works. No local
`KALSHI_KEY_ID` or `KALSHI_PRIVATE_KEY` was present; no authenticated request
was attempted and no order was placed.

## Next safe steps

1. Run the canonical read-only authentication check in GitHub Actions with the
   existing demo secrets, then run public collection through the canonical
   client and verify fresh provenance in `data/savehumanity.db`.
2. Only after fresh ingestion is verified, resume settlement and
   gate/leaderboard research. Do not treat the endpoint checks above as live
   authentication or as permission to execute orders.
3. Audit parallel/legacy client namespaces separately; they are not covered by
   the canonical routing tests.
