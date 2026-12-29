# arena/d0bdd66f — Kalshi 4.0 evidence research

## Verified starting point

The read-only Ed25519 DEMO authentication check passed in GitHub Actions run
`52436211364` on `arena/d0bdd66f-savehumanity`. The stored secret was parsed as
base64 PKCS#8 DER; authenticated `GET /portfolio/balance` returned HTTP 200.
The sanitized result is in `auth_result.json` and issue `#317`.

No orders were placed. No balance values, key IDs, private keys, signatures, or
raw authentication payloads were persisted. The public `/exchange/status` request
returned HTTP 410 (`read_endpoint_moved`), so it is not required for authentication.

## First verified collection canary

Actions run `52436648487` completed with authentication and zero orders. It collected
9,355 unique open-market records (5,000 direct listing rows plus nested event rows),
2,000 historical markets, 1,000 events, and 18,377 series. All 59 requests returned
HTTP 200. The intentional small page caps truncated events, open markets, settled
markets, and historical markets; these are partial snapshots, not complete-universe
claims. The run directory is
`runs/sh-d0bdd66f-20261229T025419Z-52436648487/`.

The canary also identified 5,000 direct-market rows without an event in the bounded
event listing. They remain explicitly `unmapped`; category assignment requires an
event-detail or series join, never a ticker-prefix guess. JSONL evidence is stored
as deterministic `.jsonl.gz` files to keep the repository durable but compact.

## Larger bounded snapshot and requested series coverage

Actions run `52437116825` collected 30,316 unique open-market records, 5,000
historical markets, 4,000 events, and the same complete 18,377-series listing in
97 requests. Its open-market, event, settled-market, and historical-market stages
remained page-capped. The early metadata/candlestick stages were sample-limited;
their row counts are not universe coverage. The corrected collector uses bounded
metadata-only event-detail reads and explicit event→series joins before candlestick
requests.

Both run reports now include a separate requested-series table derived only from
explicit category labels in the complete `/series` listing. All 13 requested labels
were observed there, including Culture (2 series), Mentions (503), and Commodities
(249); absence from a capped open-market listing is not absence of series coverage.
Run `runs/sh-d0bdd66f-20261229T025748Z-52437116825/` contains the full report.
Actions resume run `52437945797` added 100 metadata-only event-detail reads and 20
verified-join candlestick reads (218 total requests; 101 event-detail and 25
candlestick rows including earlier evidence). It recorded zero request errors and
zero orders. The remaining 1,693 event joins and 11,797 eligible candlestick
markets are explicitly partial; the run is not represented as complete-universe
coverage. Artifact `18110255860` was uploaded; its ZIP download returned an
upstream EOF in the sandbox, so content verification used the branch-local files
and manifest hashes.

## Current work

`sh_d0bdd66f/readonly_collect.py` is an isolated GET-only collector for live and
historical DEMO market evidence. It authenticates before collection, refuses
redirects and non-allowlisted paths, sanitizes credential-like fields, checkpoints
each page, deduplicates records, and preserves boundary quotes without inventing
midpoints. The matching Actions workflow writes only this research directory to
the same session branch and uploads an artifact.

## Evidence rules

- Kalshi listing prices can lag; retain request and market-update timestamps.
- Historical and live partitions must be labeled separately.
- Kalshi `result`, `settlement_ts`, and rules fields are not independent official
  settlement proof. External official sources must be joined and timestamped before
  claiming verified settlement.
- Page-cap truncation and request errors are limitations, not zero coverage.
- No ROI, win-rate, drawdown, profitability, or composite ranking is claimed from
  collection alone. Strategy simulations require frozen signals, thresholds,
  market universe, settlement rules, and independent out-of-sample data.

See `LIMITATIONS.md` and the run directories for current evidence and limitations.
