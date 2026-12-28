# SUPREME MASTER RESEARCH LINKS — session arena/144e4a93 (2026-12-28)

Session focus: three infrastructure rescues — (1) re-unblock the consolidated
canonical cycle, (2) prevent the imminent repo-wide push failure from the
unbounded time-price series, (3) fix the never-worked WS price tracker.

## Claims (all closed with evidence)

- #225 league-coverage assertion fix: <https://github.com/bendiggity33-byte/SaveHumanity/issues/225>
- #232 time-price JSONL bounding (URGENT): <https://github.com/bendiggity33-byte/SaveHumanity/issues/232>
- #239 ws-tracker fix: <https://github.com/bendiggity33-byte/SaveHumanity/issues/239>

## Pull requests (all merged)

- PR #228 — data-derived league invariant (slate aged to NCAA-only): <https://github.com/bendiggity33-byte/SaveHumanity/pull/228>
- PR #238 — bound the time-price JSONL (80 MiB cap, 40 MiB trim, full gzip archive, 6 tests): <https://github.com/bendiggity33-byte/SaveHumanity/pull/238>
- PR #242 — WS transport ported to the websockets library: <https://github.com/bendiggity33-byte/SaveHumanity/pull/242>
- PR #244 — dynamic top-volume watchlist + signer changes (introduced a regression, fixed in #248) + WS deps in workflow: <https://github.com/bendiggity33-byte/SaveHumanity/pull/244>
- PR #246 — transport resilience (retry/backoff + raw fallback + honest never_connected): <https://github.com/bendiggity33-byte/SaveHumanity/pull/246>
- PR #247 — 5 handshake rounds with growing backoff: <https://github.com/bendiggity33-byte/SaveHumanity/pull/247>
- PR #248 — root-cause seed extraction via load_private_key (reverted my DER-header regression): <https://github.com/bendiggity33-byte/SaveHumanity/pull/248>

## 1. Canonical cycle re-unblock (#225)

`data/h34ffd845025__gate_evaluations.json` aged to 12 NCAA_FOOTBALL-only
evaluations (NBA/NFL markets resolved + delisted), re-breaking
`tests/sh_5d218550__test_staking_standardization.py`'s frozen three-league
assertion and the consolidated cycle's unit-test gate. Fixed with the
faithful invariant: records' league set == source league set; count ==
evaluation count. Suite green; canonical cycle runs green again.

## 2. Time-price series bounding (#232)

`data/sh8b3f2a9c_8753329b_time_price.jsonl` reached 100,525,364 bytes
(95.87 MiB) — ~4 MiB under GitHub's hard push-reject limit, growing
~3 MB/h. Fix: `system/sh8b3f2a9e1b7d6c_main...` (sh8b3f2a9c_e08a1218_main.py)
`bound_timeseries()` — atomic trim to the most recent complete lines
(≤40 MiB) whenever the file passes 80 MiB, called after all three append
sites. The FULL 100.5 MB series is preserved byte-identical (gzip roundtrip
verified) in
`data/sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz`
(9.6 MB). Live file bounded to 150,000 rows (31.5 MB).
Tests: `tests/test_sh8b3f2a9c_timeseries_bound__sh144e4a93.py` (6).

## 3. WS price tracker fixed (#239) — live data flowing

`ws-tracker__sh-411b692f6e42df65.yml` had ZERO successful runs since
creation. Root cause (found by parallel agent arena/ed3217f3): the GitHub
secret is not a clean PEM (escaped/CRLF/base64-DER forms); the legacy
parser read the DER HEADER as the Ed25519 seed → wrong key → HTTP 401 on
every signed call. My contribution: websockets-library transport
(reconnect/backoff, dual-URL, honest never_connected), raw-socket fallback,
dynamic top-volume watchlist (the static Dec-25 default collected 0 rows),
run-state evidence committed even on failure, and 18 offline tests
(`tests/test_sh8c_ws_websockets_transport__sh144e4a93.py` +
ed3217f3's handshake tests).

**Verified live:** dispatch run 52238005133 → `ok:true, rows:3472,
transport:"websockets"`; `state/price-series__sh-98fac96a54f6fae7.jsonl`
now holds 7,541 live `kalshi_demo_ws` rows (was 9 synthetic samples).
My own mid-session regression (PR #244's `raw[:32]` seed fast-path
re-breaking auth for ~25 minutes) was diagnosed via the in-repo run-state
chain and reverted in PR #248 with a regression test.

## Verification snapshots

- Full suite on main: 1311 passed / 1 skipped / 3 xfailed / 4 xpassed
  (single-run bot-race transients documented on the PRs; two consecutive
  clean runs).
- Registry: 2,042 files, 0 collisions at PR #248.

## Flagged for review

- Transient Kalshi demo-auth 401 bursts (observed 05:42Z/06:01Z, recovering
  within minutes): absorbed by in-run retries; if they persist at scale,
  the signing timestamp window may need investigation.
- Some live ticker frames transmit price 0.0000 (deep-OTM strikes) —
  recorded as transmitted; a mid-spread fallback could be added later.
- The dcdc714b ws-tracker's green runs are graceful no-ops ("no tickers
  configured") — its track-list glob matches nothing; its owner should
  either populate the list or retire the workflow.
- `state/ws-track-last-run.json` push can lose races to fast-moving main
  (observed once); the next run always re-lands it.
- Registry code-path scoping (h9c4e + 4590afe6) still excludes
  `savehumanity_534a81c9/` and `research/` from exact checks.

## Related session docs

- Previous: `SUPREME_MASTER_RESEARCH_LINKS_b2def78a.md`,
  `SUPREME_MASTER_RESEARCH_LINKS_38396c98.md`
- Live price-time evidence: `state/price-series__sh-98fac96a54f6fae7.jsonl`
  (grows every 2h via the ws-tracker cron; every 15 min via
  `h7a644a53057__live_tracker_workflow.yml`)
