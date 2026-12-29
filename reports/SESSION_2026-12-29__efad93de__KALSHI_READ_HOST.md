# Session 2026-12-29 — arena/efad93de — Kalshi DEMO REST read/write migration

## Scope and safety

- Branch: `arena/efad93de-savehumanity`; base: `013891099f5f35b22238417342eac4e5cc3d3cc1`.
- Kalshi **DEMO only**. This session did not dispatch the live trading mode and did not intentionally place a new order.
- Credentials were used only by the existing read-only GitHub Actions auth workflow. No key or private-key material is stored or printed here.
- The issue board already contains a separate claim for read-host routing (issue #294). This branch is therefore an integration candidate for that fix, not authorization to modify other agents' claimed strategy/research scopes.

## P0 finding and official evidence

The committed run at base `0138910` returned HTTP 410 `read_endpoint_moved` for both market reads and `/exchange/status`. Kalshi's official documentation says:

- Demo REST reads: `https://external-api-read.demo.kalshi.co/trade-api/v2`.
- Demo REST writes: `https://external-api.demo.kalshi.co/trade-api/v2` (or the shared `https://demo-api.kalshi.co/trade-api/v2` for both roles).
- The dedicated demo trading host stopped accepting GET requests on 2026-12-28.
- Signing remains timestamp + method + full path without query; the hostname is not signed.

Sources (retrieved 2026-12-29): https://docs.kalshi.com/getting_started/api_environments , https://docs.kalshi.com/getting_started/demo_env , https://docs.kalshi.com/changelog .

## Implemented

1. `savehumanity/config.py`: added `KALSHI_DEMO_READ_URLS` with the dedicated read host and shared-host fallback.
2. `savehumanity/kalshi_client.py`: added separate `read_base_url` and write `base_url`; every GET uses the read role, while POST/PUT/DELETE use the write role. Both roles are revalidated on every request. The dedicated read host cannot be configured for writes, and production/lookalike hosts remain refused.
3. `savehumanity/kalshi_markets.py` and `savehumanity/pipeline.py`: ingest provenance and execution readiness validate the read/write roles; market provenance records the actual read destination.
4. `savehumanity/market_slate.py`: the slate execution guard now validates both roles too.
5. `savehumanity/settled_history__sh04453c81.py`: the direct public GET collector now defaults to and validates the read host.
6. `savehumanity/auth_check.py`: repaired the previously broken standalone entrypoint (it imported nonexistent `KalshiConfig`/`KalshiDemoClient`) to use `KalshiClient` and GET-only exchange-status, balance, and positions reads.
7. `savehumanity/validation.py`: market provenance accepts both historical write/shared URLs and the new read host, so fresh ingest remains verifiable without invalidating old batches.
8. `savehumanity/category_probe__sh41d75d7f.py`: the public GET probe now defaults to and explicitly configures the read role instead of passing the read host as a write URL.
9. Added `tests/test_kalshi_read_write_split__sh_efad93de.py`: routing matrix, shared-host compatibility, role rejection, mutation fail-closed behavior, signing path, ingest provenance, read-only auth, settled-history coverage, hashed read-host provenance, and category-probe role capture.
10. Repaired the Actions artifact-commit path: the sanitized auth check now uses a temporary DB, and the auth, canonical-cycle, v4, and Kalshi 4.0 workflows rebuild `file_registry.json` before committing generated files. This prevents a sanitized auth result from making the next workflow's integrity tests fail.
11. Sanitized persisted auth output to balance field names only (not account values), and made the Kalshi 4.0 commit-back retry-safe with remote-head overlays plus sanitized artifact upload. The client API used by explicit balance callers is unchanged.

## Live verification

- Manual canonical auth workflow run **52436609199** completed successfully on this branch.
- Durable result `data/auth_checks/latest_auth_check.json` at remote commit `57f4d024a66b7762fb5a27d5abb6b1443829a23b` records:
  - `secrets_present: "true"`
  - `authenticated: true`
  - `exchange_status_ok: true`
  - `error: ""`
  - tested code commit `2cdfa30dcbb6637ce5cb74a78b39c2a947f58c68`.
- The earlier v4 auth dispatch **52435020276** also completed successfully, but its log archive could not be downloaded from this sandbox; the durable manual-auth result above is the evidence used for the authenticated claim.
- The v4 `mode=collect` dispatch **52435146949** eventually completed successfully and committed durable result **`4bc129b`**. Its summary records `authenticated=true`, `errors=[]`, 4,838 Kalshi markets fetched, 1,622 price ticks recorded, and `bets=0`, `signals=0`, `settled=0`. Auth output is persisted with balance field names only, never account values. `provenance_ok=false` remains a collect-only limitation, not trading authorization.
- The first Kalshi 4.0 read-only workflow dispatch **52437091534** failed in its test step on the older pushed commit. Its auth, collection, and analysis steps were skipped; it produced no verified live-collection result. The failure was a stale registry hash for the Actions-written auth artifact, which the follow-up registry rebuild and workflow commit-path repairs address.
- A corrected Kalshi 4.0 read-only workflow dispatch **52438361163** was queued on commit `3872cbc` when this checkpoint was written; no result is claimed until it finishes.
- Public `fetch_page` samples independently reached the new read host. Raw JSON and SHA-256 provenance are preserved in `data/kalshi_read_host_nba_sample__efad93de.json`, `data/kalshi_read_host_exchange_status__efad93de.json`, and `data/kalshi_read_host_sample_manifest__efad93de.json`. The sample is a connectivity check, not a representative dataset.

## Offline verification and simulation

- Full repository suite: **1,548 tests collected; full run passed** after the routing, provenance/probe, workflow/registry, and auth-sanitization repairs.
- Seed pipeline in an isolated temporary DB/artifact root: `signals=8`, `bets=0`, `rejections=8`, `settled=0`, `provenance_ok=false`, ledger verification `ok=true`. Synthetic data still cannot authorize a bet.
- Gate tournament refresh over 243 stored signals on a consistent copy of the v4-collected DB: current emitting configuration produced 8 counterfactual bets on $46.62 stake with 28.0% **model-implied** ROI. This is not realized profit and was not used to change thresholds.
- The refreshed price/time study contains 4,250 moves, 3,186 series-init artifacts, and 1,064 usable moves. Jump alignment is 35/57 (`p=0.05558`); tick-derived alignment is 17/20 (`p=0.00129`). These are exploratory associations, not proof of a tradable edge.
- Separate Kalshi 4.0 as-if-held settlement bridge: n=7, 3 wins, cost $16.40, fees $0.83, net PnL **+$3.77**, net ROI **+22.99%**, max drawdown $4.90. Wilson95 win-rate interval `[0.1582, 0.7495]`; mean-trade breakeven 0.327; Poisson-binomial one-sided p=0.28244. **Not statistically significant; no strategy promotion.**
- The canonical `settlements` table remains at 0. The 7-row bridge is explicitly as-if-held and must not be blended with closed-trade PnL or booked as verified account performance until demo fills are reconciled.

Raw durable research outputs are preserved as `data/strategy_leaderboard__efad93de.json`, `reports/STRATEGY_LEADERBOARD__efad93de.md`, `data/kalshi4_726d6842__payload__efad93de.json`, and `reports/KALSHI4_ANALYSIS__efad93de.md`.

The read-only category audit in `reports/KALSHI_CATEGORY_COVERAGE__efad93de.md` and `data/kalshi_category_coverage__efad93de.json` covers 41,532 source-filtered Kalshi DEMO market rows. All requested named categories are present except an exact `Companies` label, which is flagged for classification review rather than inferred. Category counts were validated against a separate direct DB count.

## Suggestions / improvements and next actions

1. Keep the read/write split as a permanent routing invariant; add role-specific tests whenever another canonical collector is introduced.
2. Inspect corrected Kalshi 4.0 read-only run **52438361163** when Actions capacity clears; run **52437091534** did not reach collection. The successful v4 collect is durable at `4bc129b`.
3. Reconcile demo orders, fills, and positions before treating open/resting rows as holdings or booking bridge PnL.
4. Audit legacy parallel clients separately; do not rewrite another agent's claimed scope in this branch.
5. Reassess gate configurations only with a larger, genuinely settled, out-of-sample sample. The current positive bridge result is a hypothesis, not evidence for loosening gates or increasing stake.

Checkpoint: `data/sh_efad93de_checkpoint.json`. Session index: `SESSION_LOG__sh_efad93de.md`.
