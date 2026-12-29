# Session shf41d53bd — Kalshi 4.0: P0 demo read-host routing + ROI refresh (2026-12-29)

- Branch: `arena/f41d53bd-savehumanity` (base `0138910` of main)
- Claim: [#294](https://github.com/bendiggity33-byte/SaveHumanity/issues/294)
- Directive: Kalshi GitHub 4.0 (data collection, simulations, validation-gate
  strategy tournament, ROI tracking, demo-only execution).
- **Demo orders placed this session: 0.** Sandbox egress to `*.kalshi.co` is
  allowlist-blocked (github/pypi/npm only); live verification is via the
  read-only auth-check workflows dispatched from this branch (see §5).

## 1. P0 defect found at HEAD: demo GETs answer HTTP 410

Committed evidence on main @0138910:

- `auth_check_summary.json`: `HTTP 410 GET /exchange/status:
  {"error":{"code":"read_endpoint_moved","message":"Use
  https://external-api-read.demo.kalshi.co with the same request path."}}`,
  `authenticated: false`.
- `pipeline_summary.json`: same 410 on `GET /markets?...`, `provenance_ok: false`.
- 600-row `market_resolutions` ingest and the audit log show repeated 410s on
  `/portfolio/balance`, `/portfolio/positions`, `/markets`.

Root cause (official docs, fetched this session —
<https://docs.kalshi.com/getting_started/api_environments>): Kalshi split
demo REST hosts; the **trading host stopped accepting GETs on 2026-12-28**.
Reads (public market data AND authenticated balance/orders/fills/positions)
belong on `https://external-api-read.demo.kalshi.co/trade-api/v2`; writes
(POST/PUT/DELETE) stay on `https://external-api.demo.kalshi.co/trade-api/v2`;
the shared `https://demo-api.kalshi.co/trade-api/v2` serves both. Paths,
queries and signing (hostname excluded) are unchanged. Production has the
same split with a 2027-01-14 cutoff — irrelevant here (real money disabled),
but the same routing shape.

### Fix (canonical `savehumanity/`)

| File | Change |
|---|---|
| `savehumanity/config.py` | `KALSHI_DEMO_READ_BASE_URL` / `_TRADING_` / `_SHARED_` constants; `KALSHI_DEMO_BASE_URLS[0]` is now the **read** host; exact-host helpers `demo_base_role`, `demo_read_base_url`, `demo_trading_base_url` (https + exact host + `/trade-api/v2` path, fail-closed). |
| `savehumanity/kalshi_client.py` | `_assert_demo_base_url` allowlists the read host; per-request routing GET→read, non-GET→trading (shared→itself); `read_base_url`/`trading_base_url` properties + `url_for()`; redirect-origin check now compares against the *effective* host; `place_order` asserts the trading derivation never resolves to the read role; `is_read_endpoint_moved()` detector + actionable 410 messages. |
| `savehumanity/settled_history__sh04453c81.py` | GET-only `PublicTransport` defaults to / maps to the read host. |
| `savehumanity/kalshi_markets.py` | Provenance source URL now records the **read** base actually serving GETs; **targeted resolutions pass** (see §3). |
| `savehumanity/auth_check.py` | **Was broken**: imported nonexistent `KalshiConfig`/`KalshiDemoClient` (3 workflows invoke it and tolerated the failure). Rewritten on canonical `KalshiClient`: unsigned status GET + signed balance GET, exit 0/1/2. |
| `sh_arena8804f45e/kalshi_client.py` | Legacy client behind `tools/auth_check.py` / `demo-auth-check` workflow defined `DEMO_READ_BASE` but never routed to it — same one-method routing added. |
| `.github/workflows/sh8b476043__*.yml`, `sh_3dcf8352_rolling_*.yml`, `sh_5d9766f0_ci.yml`; `savehumanity/maxexec_c57367ad.py` | Inline unauthenticated/signed GET probes pointed at the trading host → read host. |

Backward compatibility: `base_url` may still name **any** allow-listed demo
host (existing workflows/tests pass trading or shared); the effective host is
derived per request and re-derived after caller mutation of `base_url`
(existing hostile-mutation tests still pass, transport never reached).

### Tests

`tests/test_read_host_routing__shf41d53bd.py` — 39 tests: config-helper matrix
(3 hosts × read/trading derivation, lookalike/production/userinfo/port/http
rejection), client routing matrix (GET balance/markets/status/orders, POST
order, DELETE × 3 configured bases), order-never-to-read-host invariant,
mutation re-validation, host-independent Ed25519 signature verification
against the documented pre-sign text, 410 detector + message, settled-history
transport mapping, category-probe default, canonical+legacy auth-check
routing. Full suite: green except the 2 registry-freshness tests, fixed by
regenerating `file_registry.json` (see session log).

## 2. Strategy / ROI refresh (read-only DB copy, 2026-12-29)

Method: committed `data/savehumanity.db` copied to /tmp; all analysis
read-only on the copy. Tournament: `python -m savehumanity.gate_tournament`
(432-config sweep) → `reports/STRATEGY_LEADERBOARD__shf41d53bd.md`,
`data/strategy_leaderboard__shf41d53bd.json`.

**Realized (the only realized ROI that exists):**

- Trades: 19 total — **2 closed, 15 executed, 2 resting**. `settlements` = 0.
- Closed: trade 1 −$1.25 (the $0.02 decided-market incident) + trade 2 +$0.66
  = **−$0.59 on $4.84 stake → ROI −12.2%** (n=2; a finding, not a measurement
  of the current guarded system).
- Signals: 243 (19 BET / 224 REJECT).

**Counterfactual (model-implied, NOT realized):**

- Current emitting config (k≥8/10, hard provenance+risk, EV≥0.03, dis≤0.15,
  px≥$0.10): 8 CF bets, $46.62 stake, model-implied ROI **+28.0%** ($13.06),
  STABLE across both walk-forward halves (n=4+4, mean EV $0.038/$0.083).
- Sweep top rows are degenerate duplicates (k5–k8 identical when the hard
  provenance gate binds) with px-floor $0.0 configs on top at +107–124%
  **model** ROI but only +3–19% mark-to-market. With settled_n=0 these rank
  hypotheses only; **no threshold change is proposed** — the promotion rule
  (settled n ≥ 30 + Wilson>breakeven) is nowhere near met, and frozen
  pre-registrations stay frozen.

## 3. Second defect: resolution sweep never reaches open sports trades

`market_resolutions` held 600 rows (239 yes / 361 no) with **zero overlap**
with the 17 open trade tickers, and the dry-run settlement planner
(`resolution_settlement.settle_from_resolutions`, default policy OFF in live
config) correctly planned nothing. Cause: `ingest_resolutions` sweeps only
the first `max_pages=3` of the newest-first settled listing, which hourly
crypto series crowd out.

Fix in `kalshi_markets.ingest_resolutions`: after the global sweep, one
`GET /markets/{ticker}` per distinct open-trade ticker lacking a resolution
(read-host routed); unsettled/wrong-ticker rows are skipped, failures logged
per-ticker, `resolutions_targeted_recorded` recorded in the summary. This
feeds the existing planner; actually *applying* exchange-resolution
settlement in live runs still requires the owner policy flag
`Config.settle_from_kalshi_resolutions` (unchanged, default OFF — #97 family).

## 4. Known-broken legacy surfaces (flagged, not rewritten — L13 policy)

Still pointing GETs at the demo trading host (410) or importing stale client
names; historical/session trees, consolidated under issue #71 scope:

- `savehumanity/arena_d6aa/config.py` base list; `savehumanity/maxexec_c57367ad.py`
  signed-check import of nonexistent `KalshiDemoClient` (its public probe was
  fixed here; signed path still stale).
- `scripts/sh_cf882b50__jump_slate_weather_analysis.py` hardcoded markets URL.
- `.github/workflows/sh_3dcf8352_kalshi_demo_readonly_auth.yml`
  `KALSHI_DEMO_BASE_URL` default = trading host (feeds that tree's own
  client; changing the default could break its write path — owner decision).
- `src/*` parallel trees (6 files reference the trading host).

Text-only mentions (no request issued) in `scripts/maxexec_report__shb43229d2.py`,
`scripts/sim_coverage__shc90b98dd.py` are harmless.

## 5. Live verification

Sandbox cannot reach Kalshi (TLS EOF / allowlist — verified again this
session by design assumption of L1/L11; no sandbox live claim is made).
Post-push verification dispatched from this branch: canonical v4 workflow
`auth-check` mode and/or `demo-auth-check` (read-only). Results are recorded
in the session log / PR, never invented from a green checkmark alone —
workflow conclusion + committed sanitized result files are the evidence.

**Executed 2026-12-29 (all read-only, 0 orders):**
`demo-auth-check` 52434943077 success → committed result `status: ok`,
`/portfolio/balance`, 2026-12-29T02:41:18Z. Canonical v4 `auth-check`
52435037706 success. Canonical v4 `collect` 52435215737 success → committed
`pipeline_summary.json` with `"errors": []`, 1,818 ticks, ledger ok.
Push CI: `sh8b3f2a9c CI` + `tests` success; `ci.yml` failure is pre-existing
on main (last 3 merges #286/#287/#290 also failed it; pristine-worktree full
suite passes locally incl. 3 hash seeds; job logs EOF-blocked in sandbox).

## 6. Decisions & open questions

- D1 (done): split routing over shared-host-only — matches Kalshi's own SDK
  (≥3.42 routes GETs to the read host), keeps trading-host latency for writes,
  shared host still works unchanged for any caller pinning it.
- D2 (done): default base = read host. GET-dominated collectors are correct
  by default; writers derive the trading host and can never land on read.
- Q1 (owner): enable `settle_from_kalshi_resolutions` once the targeted sweep
  has landed live rows? Until then realized ROI remains n=2.
- Q2 (owner/#71): retire or fix the legacy trees in §4; workflow fleet still
  ~80 files with overlapping crons.
- Q3: sports demo orders were geo-blocked (403, #110/L18) — eligibility per
  category still unverified by order (category-probe session's D1–D3 stand).
