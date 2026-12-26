# Session sh20e0bddf — market-slate v2, exits v3, report integrity (2026-12-26)

Session: `arena/20e0bddf-savehumanity` · Claim: [#106](https://github.com/bendiggity33-byte/SaveHumanity/issues/106)
Base: `30f116c` of main. Scope deliberately non-overlapping with #95 (gate
taxonomy), #103 (deep-analysis), #71 (workflow consolidation), #89
(walk-forward), #102 (trade-integrity audit).

## Audit evidence (from committed `data/savehumanity.db`, read-only copy)

- 10 live DEMO trades placed (SH-STRAT-005 v1): 1 closed (-$1.25), 9 `resting`.
  0 settled. Estimator disagreement on the 12 BET signals: **0.167–0.522**.
- **11 of 12 BET signals failed the AGREEMENT gate.** In v1, estimator B was
  `1 − opposite_leg_ask` (the market quote itself), so disagreement ≡
  |model − market| ≡ edge magnitude: the gate punished exactly the largest
  edges, and the staking ladder de-staked them for the same reason. The
  "two independent estimators" requirement was not met on this path.
- Sigma inconsistency: `market_slate.simulate_margin_mc` used
  `sd·√2` while `estimators.estimator_a` and `simulation.simulate_game` use
  `sd` (MARGIN_SD is already the margin s.d.) — slate probabilities were
  squashed toward 0.5.
- Trade 1 (`KXNBAGAME-26DEC25PHILAL-LAL`, entry $0.02 ×125): HARD_STOP fired
  at $0.01 (adverse $0.01) while `EV_now=+$0.250` — a 1-cent penny move forced
  a -$1.25 exit on a still-positive-EV position.
- Trade 2 SELL and later slate orders drew **HTTP 403**:
  `Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports,…`
  (see `limitations_log`). The demo account's sports trading is geo-blocked;
  buys placed earlier still sit `resting` (unfilled), yet the exiter blindly
  attempted SELLs on them.
- Reports labelled the whole trade report "SYNTHETIC SEED" whenever any seed
  game existed — mislabelling the 10 real demo trades as fictional — and the
  portfolio summary counted `status='settled'` only, so the -$1.25 realized
  exit vanished from every headline (Settled 0 · PnL $0.00).

## Counterfactual (same stored ratings, recomputed offline)

| Matchup | exp. margin | pA old (sd·√2) | pA new (sd) | pB win% | \|pA_new−pB\| |
|---|---|---|---|---|---|
| LAL vs PHI | +0.98 | 0.523 | 0.532 | 0.547 | 0.014 |
| OKC vs MIN | −3.90 | 0.409 | 0.373 | 0.413 | 0.040 |
| PHX vs DAL | −3.49 | 0.419 | 0.386 | 0.390 | 0.004 |
| LAC vs MEM | +3.57 | 0.583 | 0.617 | 0.599 | 0.018 |
| CHA vs ATL | −1.21 | 0.472 | 0.460 | 0.512 | 0.052 |
| LAC vs PHI | +0.66 | 0.515 | 0.522 | 0.483 | 0.039 |
| CHA vs MIA | −1.25 | 0.471 | 0.459 | 0.494 | 0.036 |
| MIL vs ORL | +3.42 | 0.580 | 0.612 | 0.576 | 0.037 |
| OKC vs HOU | −2.96 | 0.431 | 0.402 | 0.430 | 0.028 |
| CLE vs BOS | +1.80 | 0.542 | 0.560 | 0.523 | 0.036 |

New disagreement range **0.004–0.052** (sanity: ≤ AGREEMENT threshold 0.15).

## Changes (each frozen/tested, v1 specs untouched)

1. **SH-STRAT-005 v2 preregistered before its first bet**
   (`savehumanity/strategies.py`, frozen hash verified by `freeze_all` test):
   estimator B = win-rate logistic `0.5+0.5·(wp_h−wp_a)`, `(wins+2)/(games+4)`
   shrinkage, labelled fat-tail fallback when W/L missing; market opposite-leg
   quote demoted to blend prior + EDGE_VS_MARKET reference; margin sigma = sd.
   `market_slate.py` emits v2 from now on; v1 remains frozen history.
2. **Exits v3** (`exits.py`, `config.py`): HARD_STOP also requires adverse
   ≥ $0.05 (`exit_hard_stop_min_adverse_usd`); `resting` orders are deferred
   (`EXIT_DEFERRED_UNFILLED`, ledger entry) instead of blind SELLs;
   `refresh_open_order_statuses()` promotes exchange-confirmed fills each
   cycle. Zero effect on the 9 currently-open positions (all entries ≥ $0.21).
   One upstream test fixture (`status="resting"` live-sell) updated to a filled
   position — it encoded the blind-sell bug; its V2 sell-body assertions kept.
3. **Reports** (`reports.py`): per-source provenance banner (MIXED with exact
   demo-trade count); realized PnL/ROI = settled + closed exits; rankings
   include exits with Status column; win-rate denominator = settled only.
4. **Dashboard** (`dashboard.py`): inline SVG price-vs-time sparklines on the
   Trade Analysis page; realized summary incl. exits. Projection/bet surface
   separation unchanged.
5. **Collectors** (`collectors.py`): `_fetch` retries transient failures
   (timeout/DNS/5xx/429, ≤3 attempts, backoff); deterministic 4xx not retried.
6. **Weather** (`weather.py`): `record_actual`, `evaluate_actual`
   (threshold resolution from latest actual + last forecast), `event_study_all`.
7. **Regenerated** reports + dashboard from the real DB (read-only copy) and
   `file_registry.json`; superseded CI registry failure fixed by regeneration.

## Verification

- New tests `tests/test_slate_v2_exits_reports__sh20e0bddf.py` (12 tests) +
  full suite green except pre-existing registry staleness (fixed by regen).
- Mock-mode E2E on a DB **copy** (`--mode mock --artifact-root /tmp`, real DB
  untouched): v2 prereg frozen, ledger chain verified (660 entries, ok),
  44 v2 signals emitted, **AGREEMENT passed 44/44** (v1 BETs: 1/12),
  e.g. sig 228 disagreement 0.0136 → High tier candidate, correctly REJECTED
  in mock on FRESHNESS + RISK_LIMITS (stale stored quotes/execution not ready).
- Live verification on this branch (canonical-cycle workflow):
  auth-check run 52010357669 **success** (ledger `auth_check` appended, v2
  prereg frozen into branch DB, trades unchanged at 10 — read-only confirmed);
  collect run 52010688607: cycle+auth ✓ but artifact push ✗ ×8 → root-caused
  to the 100MiB GitHub file limit (DB at 99.76MiB, ticks 98.4% duplicates).
  Fixed by tick dedupe/prune/compaction (104.6MB→13.0MB; trades/signals/
  ledger counts unchanged, chain OK) and collect re-dispatched: run 52011863321 **success** in 55s — markets
  26,227→30,227 re-ingested live, ticks recording with dedupe, artifacts
  committed first attempt, DB 14.8MB, trades unchanged (10).
  No real-money path exists in code (`ALLOW_REAL_MONEY=False`, demo hosts only).

## Flagged for review (no silent fixes)

- **Geo-block**: demo account cannot trade Sports in its registered region
  (403 on sports orders/exits). All 9 open v1 positions are `resting`/unfilled
  and cannot be sold until filled; they expire/settle via the ladder. Owner
  decision: change demo account region or accept research-only sports slate.
- **Tier-B provenance policy (#97)** unchanged: ESPN ratings drive slate
  projections under SH-STRAT-005's own frozen provenance rule; the sports
  profile (SH-STRAT-001) still requires stats.nba.com. No gate loosened.
- Weather: only SEED_SYNTHETIC revisions exist; live NWS→ticker mapping needs
  a verified city/station table (not invented here). Seed event-study Δprice
  is 0.0 at the 900s window (seed tick spacing) — method demo only.
- `file_registry.json` on main was stale (the one CI failure on this branch
  before regeneration); regenerated here — coordinate with #103/#90.
