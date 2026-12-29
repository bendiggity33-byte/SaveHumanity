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

## Actions verification (2026-12-29 UTC)

- GitHub Actions run `52465368244` completed the canonical read-only auth
  workflow successfully. The fetched sanitized result at
  `2026-12-29T06:34:17Z` records `secrets_present=true`, `authenticated=true`,
  and an empty error. No balance values or credentials were persisted. Its
  `exchange_status_ok=false` is a legacy-schema flag, not evidence that the
  public status request failed.
- GitHub Actions run `52465472381` completed the collect-only workflow. The
  fresh `kalshi_demo_markets` ingestion (id 57) was retrieved at
  `2026-12-29T06:34:55.740919Z` from
  `https://external-api-read.demo.kalshi.co/trade-api/v2/markets`, with 4,802
  raw records, payload SHA-256
  `125e38e20e488b18208f50692464716632777113dd0e26f2a83228b795dc365a`, and
  `pages=20;truncated=True` (not a complete universe capture).
- All 4,802 rows in that fresh batch pass `market_provenance`. Database counts
  changed from 37,472 to 41,546 markets and from 39,966 to 40,681 price ticks;
  trades stayed at 19 and settlements stayed at 0. No orders were placed and
  no settlement, gate tournament, or leaderboard workflow was run.
- The full `tests/` suite passed with exit 0 in 117.187 seconds. The registry
  has 2,394 files, zero collisions, and zero hash mismatches against a fresh
  rebuild.

## Next safe steps

1. Owner review of the fresh ingestion/provenance evidence may permit
   settlement and gate/leaderboard research to resume; this checkpoint does
   not authorize real-money trading or order placement.
2. Audit parallel/legacy client namespaces separately; they are not covered by
   the canonical routing tests.
