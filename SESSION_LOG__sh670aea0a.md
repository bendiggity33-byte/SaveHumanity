# Session log — arena/670aea0a-savehumanity (2026-12-28)

Branch `arena/670aea0a-savehumanity` from `4262eac` (main, PR #233 merge).
Claim: https://github.com/bendiggity33-byte/SaveHumanity/issues/259
(scope checked against open claims #255/#256/#257 first; this session's
scope is the isolated `sh_670aea0a/` tree + tests + scoped root docs +
mechanical registry rebuild; canonical DB opened read-only only).

## What was verified (not assumed)

1. **Baseline suite:** 1,4xx tests collected; full run = exactly **1 failure**
   (`test_registry_current_except_volatile_run_outputs`: committed
   `file_registry.json` missing `scripts/sh_f100c565_analyze_db.py` and
   `scripts/sh_f100c565_time_price_study.py`). Fixed by registry rebuild
   this session; see PR diff.
2. **Tamper-evident ledger:** canonical `verify_chain` on the committed DB
   → `{ok: true, entries: 672}`.
3. **Seed pipeline end-to-end** on a disposable DB copy + artifact root in
   /tmp (`python -m savehumanity --mode seed --db … --artifact-root …`)
   → completes, writes all reports + 9 dashboard pages, 0 registry
   collisions. Shared DB untouched.
4. **Read-only demo auth check** (`--mode auth-check`, DB copy) → graceful
   `authenticated:false` (no secrets in sandbox), zero orders attempted. **Update after merging main:**
   parallel session sh9531e0ea's Actions run recorded `status: ok` on
   `GET /portfolio/balance` at 2026-12-28T06:33Z (`data/sh-arena8804f45e-auth-check-result.json`
   on main) — demo auth works from Actions egress with the repo secrets; only this sandbox lacks them.
5. **Network probes:** Kalshi demo / ESPN / weather.gov / cdn.nba.com → HTTP
   000 from this sandbox; api.github.com → 200. (Limitations L1/L2.)
6. **Kalshi demo API facts verified against official docs** via web search:
   demo REST `https://external-api.demo.kalshi.co/trade-api/v2`; Ed25519
   (recommended) or RSA-PSS signing of `timestamp+METHOD+path` (no query
   string), 30 s timestamp tolerance — https://docs.kalshi.com/getting_started/api_keys
   and …/getting_started/quick_start_authenticated_requests ;
   demo WS `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2` —
   …/getting_started/quick_start_websockets . These match the canonical
   client/base-URL constants in `savehumanity/config.py`.

## What was built

- `sh_670aea0a/sh670aea0a__session_analysis.py` — read-only analysis engine
  reusing canonical gates/staking/exits/estimators/ledger/rho code.
  Generates payload JSON, the TRADE ANALYSIS & STRATEGY RESEARCH report
  (every trade with verbatim entry/exit reasoning + gate rows, ranked
  trades, ranked strategies/leagues, gate ablation, 1-unit standardization
  for all 193 signals, exit counterfactual, correlations, seed-calibration
  verdict, Q1–Q16), the daily slate price-USD × seconds report (28 games,
  52 moneyline markets, props, nine-of-ten legs, naive-vs-rho parlay),
  time×price buckets, weather study, and the standalone dashboard
  (projection/bet surfaces separated; disagreement headline).
- `sh_670aea0a/sh670aea0a__preregistration_amendment.md` — frozen
  SH-STRAT-007 amendment (A1 guards + 1-unit ladder + exits v3 + exact
  settlement rule). Freeze hash over the `PENDING` text:
  `c48f9e3b8d2147b9cddec2fdd1dbee1abca6e582d601fba1e3260f049d573406`.
  Integration agent freezes it in the DB before first use.
- `tests/test_sh670aea0a__session_analysis.py` — 8 tests (read-only
  guarantee incl. DB hash invariance, ablation, staking tiers + A1 guard,
  parlay naive/copula, Windows-safe names).
- `docs/sh670aea0a__dashboard.html` — copy of the dashboard so GitHub
  Pages (docs/ path) publishes it on merge; unique filename, no overwrite.
- Scoped docs: this log, `LIMITATIONS_AND_FLAGGED_REVIEW__sh670aea0a.md`,
  `SUPREME_MASTER_RESEARCH_LINKS__sh670aea0a.md`; coordination-board rows.
- `file_registry.json` rebuilt (fixes the 1 pre-existing failure; adds this
  session's files). No other shared outputs edited.

## Headline results (canonical DB snapshot, demo only)

- 193 signals × 10 gates; 12 BETs; 49 signals reached ≥8/10, 37 of them
  hard-gate blocked. All 12 BETs tier Low (0.25u): entry disagreements
  0.12–0.52. A1 guard blocks 1 historical BET (signal 81, $0.02 penny).
- Trades: 10 placed; closed −$1.25 (penny hard-stop, 1-cent adverse) and
  +$0.66 (thesis-invalidated exit banking a gain); 8 resting/unfilled
  ($18.71 at entry prices) — reconciliation is Q1.
- Time×price: 36,167 demo ticks; median |Δmid| rises $0.005 (>7d) → $0.04
  (≤1h to close); lag-1 autocorr of mid changes −0.29 (polling/bid-ask
  bounce signature — treat tick Δs accordingly).
- Weather: revisions seed-only; 120 real Weather markets ticked with zero
  forecast rows — mapping table is the blocker (Q4), not invented here.

## Explicitly NOT done (and why)

- No live Kalshi/ESPN/weather/NBA pulls — sandbox egress blocked (L1);
  Actions canonical workflow owns live refresh (auth-first, then
  freshness/provenance-gated rebuild, then settle).
- No demo orders placed from this session — no credentials present (L2),
  and placing trades requires the gated live cycle in Actions anyway.
- No new GitHub Actions workflow — consolidated canonical workflow already
  covers the required order of operations; adding a 77th workflow would
  deepen the known fleet defect.
- No edits to shared master-docs/DB/ledger — parallel-agent conflict
  avoidance; integration points are listed in the scoped master links.
