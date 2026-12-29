# Session log — arena/f41d53bd-savehumanity (Kalshi 4.0 read-host P0 + ROI refresh)

**Branch:** `arena/f41d53bd-savehumanity` (base `0138910` of main)
**Claim:** [#294](https://github.com/bendiggity33-byte/SaveHumanity/issues/294)
**Date:** 2026-12-29 UTC
**Full report:** [reports/SESSION_2026-12-29__shf41d53bd__READ_HOST_AND_ROI.md](./reports/SESSION_2026-12-29__shf41d53bd__READ_HOST_AND_ROI.md)

## What was wrong

At HEAD, every canonical demo **read** failed with HTTP 410
`read_endpoint_moved` (`auth_check_summary.json`, `pipeline_summary.json`):
Kalshi's demo trading host stopped accepting GETs on 2026-12-28. The
canonical client sent GETs and POSTs to one configured host
(`external-api.demo.kalshi.co`).

## Fixes (demo-only; no real-money path touched)

- `savehumanity/config.py`: read/trading/shared host constants, default base
  = read host, exact-host role helpers (fail-closed).
- `savehumanity/kalshi_client.py`: per-request routing (GET→read,
  POST/PUT/DELETE→trading, shared→itself), `read_base_url`/`trading_base_url`/
  `url_for`, mutation re-validation, order-boundary assert (never read host),
  `is_read_endpoint_moved` + hinted 410 errors. Signing unchanged (hostname
  excluded per Kalshi docs — verified by test against documented pre-sign text).
- `savehumanity/settled_history__sh04453c81.py`: GET-only transport defaults
  to / maps trading→read.
- `savehumanity/kalshi_markets.py`: provenance URL uses read base;
  **targeted resolutions pass** — one GET per unresolved open-trade ticker
  (global settled sweep reached 0/17 open NBA trades: 600 crypto-crowded rows).
- `savehumanity/auth_check.py`: rewritten (was importing nonexistent
  `KalshiConfig`/`KalshiDemoClient`); exit 0 authenticated / 1 error / 2 no-creds.
- `sh_arena8804f45e/kalshi_client.py`: same routing in the legacy
  `tools/auth_check.py` client (it defined `DEMO_READ_BASE` but never used it).
- Inline GET probes → read host: workflows `sh8b476043__*`, `sh_3dcf8352_rolling_*`,
  `sh_5d9766f0_ci`; `savehumanity/maxexec_c57367ad.py` public probe.
- Docs: LIMITATIONS L35–L37, SUGGESTIONS S37–S39, session report above.

## ROI / strategy refresh (read-only DB copy; committed DB untouched)

- Tournament rerun (243 signals): emitting config CF 8 bets, model-implied
  ROI +28.0% (not realized). Top sweep rows are px$0.0 degenerate duplicates;
  settled_n=0 → **no threshold changes** (promotion rule unmet).
- Realized: 2 closed trades = −$0.59 on $4.84 (−12.2%); 15 executed +
  2 resting open; settlements table still 0; resolution planner (dry-run)
  plans 0 until the targeted sweep lands live rows. Leaderboard:
  `reports/STRATEGY_LEADERBOARD__shf41d53bd.md`.

## Verification

- New: `tests/test_read_host_routing__shf41d53bd.py` (39 tests).
- Focused canonical/safety/signing/probe/settled-history suites: pass.
- Full suite: only registry-freshness failures until `file_registry.json`
  regeneration (done in this session; see PR).
- Manual routing-matrix check printed GET→read / POST→trading for all three
  configured bases.
- **Demo orders placed: 0.** Live re-verification via read-only workflow
  dispatches from this branch (canonical v4 `auth-check` + `demo-auth-check`);
  sandbox egress to Kalshi is blocked, so no sandbox live claim is made.
- **Live results (2026-12-29, from this branch):**
  - `demo-auth-check` run 52434943077 **success**; sanitized result committed
    by the workflow: `status: ok`, `/portfolio/balance`, checked
    2026-12-29T02:41:18Z (signed GET authenticated through fixed routing).
  - Canonical v4 `auth-check` run 52435037706 **success**.
  - Canonical v4 `collect` run 52435215737 **success**; committed
    `pipeline_summary.json` has `"errors": []` (was the 410 at HEAD),
    1,818 price ticks recorded, ledger chain ok (1,937 entries).
  - Push workflows: `sh8b3f2a9c CI` + `tests` **success**.
    `ci.yml` **failure** — but identical failures on the last 3 main merges
    (#286/#287/#290, runs 52388365724/52387515312/52386406247) precede this
    branch; full suite passes 3× on a pristine worktree of this commit
    (incl. PYTHONHASHSEED=1,2,3). Logs are EOF-unreachable from the sandbox,
    so the Actions-only failure is flagged pre-existing/environmental, not
    attributed to this change.

## Flags for integration / owner

- Legacy 410-broken surfaces (§4 of report; L35) — consolidation under #71.
- `settle_from_kalshi_resolutions` owner flag still OFF (L33/#97/#182).
- Sports geo-block eligibility still unverified by order (category-probe D1–D3).
