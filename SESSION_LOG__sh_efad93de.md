# SESSION LOG — sh_efad93de (arena/efad93de-savehumanity, 2026-12-29)

Full report: [`reports/SESSION_2026-12-29__efad93de__KALSHI_READ_HOST.md`](reports/SESSION_2026-12-29__efad93de__KALSHI_READ_HOST.md)  
Checkpoint: [`data/sh_efad93de_checkpoint.json`](data/sh_efad93de_checkpoint.json)

## Claim / scope

Kalshi 4.0 P0 repair for the 2026-12-28 DEMO REST GET cutoff: route all GETs to the dedicated read host, keep writes on the trading host, preserve signing and demo-only fail-closed guards, repair the standalone auth entrypoint, and verify through read-only Actions plus offline tests.

## Done

- Added canonical read/write URL roles and regression tests; updated market ingest, slate guard, settled-history collector, and standalone auth check.
- Rebuilt `file_registry.json`; full suite green (1,548 collected tests).
- Isolated seed simulation: 8 signals, 0 bets, 8 rejections, valid ledger; synthetic provenance remains a hard stop.
- Read-only Actions auth run 52436609199: `authenticated=true`, `exchange_status_ok=true`, no orders placed by this session's dispatch.
- Public fetch_page samples reached the read host; raw JSON + SHA-256 manifest saved under `data/kalshi_read_host_*__efad93de.json`.
- Kalshi 4.0 read-only workflow 52437091534 failed before auth/collection because the older commit had a stale registry hash.
- v4 read-only collect 52435146949 completed and committed `4bc129b`: authenticated=true, errors=[], 4,838 markets, 1,622 ticks, 0 bets/signals/settlements; provenance remains false in collect-only mode.
- Corrected Kalshi 4.0 read-only workflow 52438361163 was dispatched on `3872cbc`; no result is claimed while queued.
- Repaired workflow registry rebuilds and isolated the sanitized auth check's temporary DB; YAML parsing and a no-credential temporary-DB smoke check passed.
- Sanitized persisted auth output to balance field names only and added retry-safe Kalshi 4.0 artifact commit-back; regression tests cover both auth payload paths.
- Added an aggregate category-coverage audit (41,532 Kalshi DEMO rows); all requested labels are present except exact `Companies`, which remains flagged for review.
- Preserved offline gate-tournament and Kalshi 4.0 research outputs on a consistent copy of the collected DB: 4,250 moves / 1,064 usable; the 7-row as-if-held bridge is +$3.77 net / +22.99% ROI but p=0.28244 and is not statistically significant; canonical settled count remains 0.

## Pending / flagged

- Inspect corrected Kalshi 4.0 read-only run 52438361163 when Actions capacity clears; run 52437091534 did not reach its collection step.
- The successful v4 collect is durable at `4bc129b`; do not dispatch a duplicate collect.
- Reconcile actual demo fills before booking open/resting PnL.
- Issue #294 already claims read-host routing; treat this branch as an integration candidate and avoid duplicating other claimed research scopes.
- Legacy parallel clients and workflow consolidation remain separate owner scopes.

## Resume here

1. Pull/rebase the current branch, then inspect `data/auth_checks/latest_auth_check.json` and the collect run.
2. Run `.venv/bin/python -m pytest tests/ -q` (or install `requirements.txt` in a fresh venv).
3. Do not change frozen strategy thresholds from the small as-if-held sample.
