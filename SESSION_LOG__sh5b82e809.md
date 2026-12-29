# Session log — arena/5b82e809-savehumanity (sh5b82e809), 2026-12-29

Branch: `arena/5b82e809-savehumanity` (from `0138910` on main). Demo-only throughout.
Directive: continuous autonomous research loop (maximize verified data, simulations,
gate-configuration testing, ROI tracking). No questions asked; all routine decisions
taken autonomously and documented here.

## Baseline at session start (verified, not assumed)

- Canonical DB `data/savehumanity.db` (19.3 MB): 37,472 markets, 243 signals
  (19 BET / 224 REJECT), 19 trades (2 closed: −$1.25, +$0.66; 15 executed, 2 resting),
  600 `market_resolutions`, 39,966 price ticks, 56 simulations, only 41 games
  (35 Kalshi-ticker slate games, all `scheduled`; 2 synthetic finals).
- **Last cycle was dead**: `pipeline_summary.json` + `auth_check_summary.json` at base
  show HTTP 410 `read_endpoint_moved` on every GET — Kalshi split demo REST on
  2026-12-24 (GETs → read host, writes → trading host; demo GET cutoff 2026-12-28).
- Test baseline: full suite green except 2 WS tests needing the `websockets` package
  (sandbox venv lacked it; installed from PyPI — env issue, not code).

## 1. P0 fix — Kalshi demo read/trade host routing

- `config.py`: `KALSHI_DEMO_READ_BASE_URLS` / `_TRADE_` / `_SHARED_` split;
  union `KALSHI_DEMO_BASE_URLS` now read-first so GET-only callers (`settled_history`
  transport, `validation` provenance prefixes, category probe) land correctly.
- `kalshi_client.py`: `_demo_base_pair()` + `_base_for_method()` — GETs route to
  `external-api-read.demo.kalshi.co`, writes to `external-api.demo.kalshi.co`,
  shared host (`demo-api.kalshi.co`) serves both. Explicit read/trade overrides
  supported. Signing unchanged (Kalshi signs timestamp+method+path, never host).
  Production read host deliberately NOT allowlisted. Mutation-safety preserved
  (anchor + routed base revalidated every request).
- `maxexec_c57367ad.py` public GET probe moved to read host.
- Docs basis: https://docs.kalshi.com/getting_started/api_environments (demo read
  host for every GET incl. authenticated reads; trading host for POST/PUT/DELETE;
  410 `read_endpoint_moved` is the documented failure mode).
- Tests: `tests/test_kalshi_read_trade_routing__sh5b82e809.py` (12 tests: routing per
  method/family, allowlist incl. lookalike + production-read refusal, mutation
  fail-closed, signed-message invariance, 410 surfacing).

## 2. Realized settlement replay (frozen specs v1→v2)

Spec-first discipline: `strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v1.json`
frozen (sha256 `b0d26f05…`, DB hash pinned) BEFORE any signal↔outcome join.

- **v1 result: 0/243 settled.** `market_resolutions` (600 rows) contains zero
  KXNBAGAME moneyline resolutions — the generic `status=settled` sweep is crowded
  out by continuously-settling FX 15M/hourly series. Honest zero, kept on record.
- **v2 spec** (`822066b5…`, frozen before finals joins) adds, in priority order:
  S3 main-DB finals (non-seed, scores present), S2 ESPN finals in
  `data/savehumanity.sqlite3` (ESPN source URL + sha256 required, linked by exact
  date + both team names, leg via `markets.side_team`). Seed signals (112)
  excluded from the primary pool by rule (synthetic-vs-synthetic settlement would
  measure generator self-consistency). Lookahead guard on every source.
- Implementation: `savehumanity/settlement_replay__sh5b82e809.py` reusing
  `gate_tournament.signal_qualifies` + the real `confidence_tier_units`/`order_plan`
  ladder verbatim; 144-config frozen grid (k=5..10 × 3 hard sets × EV × disagreement
  × price floor) + stored-BET baseline; gross + fee-assumed net; drawdown;
  walk-forward halves; Bonferroni over 144; calibration/Brier. Pure-python Student-t
  p-values via adaptive Simpson integration of the t-pdf (an incomplete-beta
  continued-fraction draft failed closed-form checks I_x(1,1)=x in testing and was
  replaced — both implementations' test evidence is in the test file).
- **v2 results** (`reports/SETTLEMENT_REPLAY__sh5b82e809.md`, JSON payload):
  - Coverage: 17 settled (all S2), 112 seed-excluded, 114 unresolved (finals DB
    snapshot ends at Dec-27 games; Dec28+ slate has no finals evidence yet).
  - Linkage audit: all 17 hand-checked — every complementary leg pair has exactly
    one winner; team names/scorelines consistent. Trades 5/7/8/9 also resolve.
  - **Effective sample = 5 distinct games / 9 tickers** (signals repeat across
    cycles; both legs emitted). Calibration buckets are therefore game-level noise:
    Brier model 0.2597 vs market 0.3428 at n=17 must not be read as model skill.
  - Stored-BET (n=5 ladder bets): net **+$8.46** on $11.92 cost (ROI +71%), t=1.00,
    p=0.37 — **not significant**. Per-contract all-settled: −$0.0228/contract net.
  - Grid: 40/144 configs admit ≥1 settled bet (best n=4, +$11.13, p=0.22);
    **0 STABLE, 0 Bonferroni-significant**. Hypotheses H1/H2/H3 all remain
    unresolved at this n — the correct conclusion is "collect more settlements",
    not "the 8/10 config works". H2's stricter-gate configurations cannot be
    distinguished from noise yet.
  - Trade 1 (the decided-event incident): hold-to-settlement −$2.67 vs recorded
    early-exit −$1.25 → the hard-stop exit saved $1.42 vs holding. Trade 2's game
    (OKC Dec25) has no finals evidence in either DB yet.

## 3. Resolution-ingest anti-crowding fix

`kalshi_markets.ingest_resolutions` now follows the generic settled sweep with one
bounded settled pull per sports full-game series (KXNBAGAME, KXNFLGAME,
KXNCAAFGAME, KXNCAAMBGAME, KXNCAAWBGAME) — the same pattern open-market ingest
already uses. Per-series failures are logged, never fatal. Tests:
`tests/test_resolution_ingest__sh5b82e809.py` (2 tests). This is what makes future
S1 joins (and the resolution-settlement planner) actually cover traded markets.

## 4. Offline simulation verification

Seed-mode pipeline into a throwaway DB (`--db /tmp/… --artifact-root /tmp/…`):
4 games × 20,000 MC sims, 8 signals all REJECT (PROVENANCE fails on synthetic seed
by design), 0 trades, zero tracked-file mutation. Real-rating sims require the
Actions live ingest (sandbox egress is GitHub/PyPI-only).

## 5. Live verification via GitHub Actions

- Push-triggered CI on this branch: green (see PR checks).
- `auth-check` dispatch (run 52435601400): workflow success; step output itself is
  not readable from the sandbox (Actions log host not allowlisted — known limit),
  and auth-check mode exits 0 either way, so no auth claim is made from it.
- `live` dispatch (run 52435785809): full cycle — signed balance check on read host,
  market + per-series resolution ingest, ESPN Tier-B, slate sims/signals under frozen
  gates, tournament, pytest gate, commit-back to this branch. Results are appended
  below once the run lands and the commit is pulled.

## Files changed

- `savehumanity/config.py`, `kalshi_client.py`, `kalshi_markets.py`,
  `maxexec_c57367ad.py` (host routing + resolution ingest)
- `savehumanity/settlement_replay__sh5b82e809.py` (new)
- `strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v1/v2.json` (+.sha256) (new, frozen)
- `reports/SETTLEMENT_REPLAY__sh5b82e809.md`, `data/settlement_replay__sh5b82e809.json` (new)
- `tests/test_kalshi_read_trade_routing__sh5b82e809.py`,
  `tests/test_resolution_ingest__sh5b82e809.py`,
  `tests/test_settlement_replay__sh5b82e809.py` (new, 32 tests)
- `file_registry.json` regenerated (repo convention)
- Docs: this log, README session section, TRADE_ANALYSIS append, leaderboard pointer,
  LIMITATIONS entry, SUGGESTIONS entry, PROJECT_BOARD update, master links regen.

## Open items carried forward (next highest value first)

1. More settlements: after the live cycle's per-series resolution ingest + ESPN
   finals accumulate, re-run replay v2 spec (--allow-different-db, deviation logged)
   — target n≥30 distinct games before any gate-config conclusion.
2. Official Tier-A ingest still lands nothing from Actions (stats.nba.com timeouts);
   PROVENANCE remains the binding hard gate for the sports profile. Tier-B policy
   decision (Issue #97 family) still open — not changed unilaterally this session.
3. Trade settlement in canonical pipeline still waits on verified finals; S2-style
   finals evidence exists in the legacy DB but the emitting path doesn't consume it
   (resolution_settlement planner remains dry-run behind owner flag).
4. 82 workflow files; v4 canonical proposed replacement still pending owner
   consolidation (Issue #71).

## Addendum — live Actions cycle results (run 52439434475, commit c315a39)

First live attempt (52435785809) failed at the post-pipeline pytest gate and its
commit-back was skipped. Diagnosis via a temporary commit-back diagnostic workflow
(diag commit abb265d, since removed): exactly one failure,
`test_pipeline_seed_fallback_skipped_when_real_rows_exist` — a pre-existing
non-hermetic test whose real-network ESPN Tier-B ingest succeeds in Actions
(open egress) but fails silently in the sandbox. Fixed hermetically
(`fetch_espn_league_tierb` pinned in the test); CI green on cb870ff.

Re-dispatched live cycle: **all steps green** (auth-check → repairs → live →
tournament → pytest → commit-back), 11m39s. Verified live outcomes:

- `kalshi_authenticated: true` — signed GET /portfolio/balance on the **read host**
  works with repo secrets. The 410 routing fix is live-verified end-to-end.
- Markets fetched 4,838 (sports series: NBA 74, NFL 42, NCAAF 36, NCAAMB 352,
  NCAAWB 340); price ticks +1,839; 8 ≥$0.10 moves flagged.
- **Resolutions recorded: 3,560** (DB total 4,160), including **600 KXNBAGAME**
  moneyline resolutions — per-series settled pulls work. This is what unblocks
  S1 settlement joins.
- ESPN Tier-B landed for all five leagues (NBA 30 teams/11 games/1 final;
  NCAAMB 365 teams; NCAAWB 363; NCAAF 124; NFL 32). Official Tier-A NBA stats
  still time out from Actions (`provenance_ok: false` unchanged).
- 54 new signals, 2 BET decisions attempted — both orders returned HTTP 409
  `order_already_exists` (deterministic client_order_id already resting from a
  prior cycle; exchange-side idempotency prevented duplicates). No new trades
  recorded (19 total unchanged); summary `bets: 0` counts accepted placements.
- Ledger chain verified (1,937 entries, ok).

**Replay re-run on the enriched DB** (frozen v2 spec, `--allow-different-db`,
deviation logged in-report): settled 17 → **51 signals / 14 distinct games**,
all via S1 (Kalshi's own resolutions — strongest source). Headlines move
materially and honestly downward:

- Stored-BET ladder replay: n=10, net **+$2.13** on $23.70 cost (ROI +9.0%),
  p=0.83. The frozen-DB +71% (n=5) was small-sample fluke; more settlements
  regressed it toward zero. Per-contract net −$0.026.
- Grid: 40/144 net-positive, **0 STABLE, 0 Bonferroni-significant** (best config
  n=9, +$4.81, p=0.65). Gate counts k=5..8 admit identical bet sets — pass-count
  is not the discriminating axis at this n.
- Calibration: Brier model 0.2048 vs market 0.2138 (n=51 signals / 14 games) —
  still far too few independent games to claim model skill.
- Trades hold-to-settlement now resolves 9 of 19: trade 2 +$3.56 hold vs +$0.66
  recorded exit (THESIS_INVALIDATED exit forfeited ~$2.90 — cf. suggestion S26);
  trade 1 hold −$2.67 vs recorded −$1.25 (exit saved $1.42). Dec28+ games still
  await finals/resolutions evidence in this snapshot.

Conclusion unchanged but firmer: **no gate configuration is promotable; keep
collecting settlements** (target ≥30 distinct games; scheduled */15 collect +
daily live will get there). The emitting ≥8/10 + hard-gate config stays frozen.

## Addendum 2 — planner guard + CI seed-smoke fix

- `resolution_settlement._plan_rows`: ISO `settlement_ts` is now parsed (epoch
  or ISO) and evidence predating `placed_at` is skipped as `SKIP_PREDATES_ORDER`
  (same latent-crash class as the replay's `_to_epoch`, plus a lookahead guard).
  Missing evidence keeps prior behavior. Regression test added.
- ci.yml seed-smoke: after the live cycle marked the synthetic seed games final,
  seed mode against the committed DB yields 0 signals (seed skips the slate) and
  CI's `signals>0` assert failed. Smoke now uses a fresh temp DB + artifact root
  (8 signals / 0 bets locally). See LIMITATIONS L-5b6.

## Addendum 3 — merge with main (origin/main advanced during PR)

While PR #330 was open, main advanced (same-day cycles incl. #266/#279 work).
Merged origin/main into the branch and resolved 5 conflicts by union:

- `savehumanity/kalshi_markets.py`: main had independently added targeted
  resolution lookups (`series_tickers`/`tracked_tickers`/`include_db_open`,
  `ingest_research_markets`, `_upsert_resolution_row`). Unified
  `ingest_resolutions`: global sweep + per-series sweeps (explicit list, or
  session default = 5 full-game sports series when omitted) + targeted
  lookups. Both test files pass (mine + #266's).
- `LIMITATIONS_AND_FLAGGED_REVIEW.md` / `PROJECT_BOARD.md`: appended sections
  kept from BOTH sides (L35–L39/#266 and L-5b1..L-5b6/T-5b*).
- `data/savehumanity.db`: kept the branch DB (live-ingested 3,560 resolutions
  run 52439434475; main's DB is a parallel-cycle snapshot — the replay re-run
  on it reproduces settled=51). Bookkeeping commits on main are not in this
  branch's history; their artifacts remain on main.
- `file_registry.json` / `SUPREME_MASTER_RESEARCH_LINKS.md`: regenerated.
