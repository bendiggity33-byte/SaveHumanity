# Suggestions, tests & change log

Rule: a suggestion is *tested*, then implemented or removed — with the evidence
recorded here. Nothing enters the gate policy on vibes.

| # | Suggestion | Test | Verdict |
|---|---|---|---|
| S1 | Publish disagreement |A−B| as headline, blend underneath | Offline seed run: disagreement correctly ranks confidence tiers (0.07→B/C vs 0.15→C) and halves/quarters units via sizing penalty. | **Implemented** (simulation, estimators, dashboard). |
| S2 | Pin HCA to measured home-win rate | Unit: HCA>0 at 58.5% NBA rate (≈2.7pts), 4.6pts at 66% WBB rate; never fit. | **Implemented**. |
| S3 | Refuse |luck z|>2 leans | Gate G6 + tests. | **Implemented**. |
| S4 | 1-unit confidence sizing (½-Kelly, disagreement-penalized, 0.25u steps, ≤3u) | Unit tests incl. negative-EV → 0u. | **Implemented**. |
| S5 | Parlay: print ρ-adjusted price AND naive product | Seed parlay: naive 76.38¢ vs adjusted 76.44¢ with explicit `assumed-zero` flag. | **Implemented**; measured-ρ path activates with real co-hit logs. |
| S6 | Market-anchored prior weighted by OOS log-loss | Unit test: 25-history case weights model >0.5. | **Implemented** (uncalibrated flag until n≥20 settled). |
| S7 | Pure-Python signing fallback (no cryptography dependency) | RFC 8032 vector + OpenSSL PSS verification of generated RSA key. | **Implemented & verified**. |
| S8 | Tamper-evident ledger (publish pre-tip, verify post-settlement) | Unit test: hash edit detected; live seed run chain verified (6 entries). | **Implemented**. |
| S9 | Tighten gates to 9/10 when disagreement >0.15 | Needs ≥100 settled live trades to measure corr(disagreement, win). | **Queued** — standing question #3 in every report. |
| S10 | Closing-line-value entry timing (wait for better price if CLV model predicts drift) | Needs price-time ticks from live-tracking workflow first. | **Queued** — tick collection is live in code/workflows. |
| S11 | Weather: enter only on revision-stable forecasts (<1.5°F/h) | Needs NWS+Kalshi live overlap (Actions). Code + strategy frozen. | **Queued for first live slate**. |
| S12 | Always-on WS host (24/7) replacing 5-min polls | Platform limit L6; dispatch-mode WS implemented. | **Removed from Actions design**; revisit if a host is provided. |

## Change log
- 2026-12-25 — Initial end-to-end build (session claim: issue #1). Stdlib-only core:
  dual Ed25519/RSA-PSS signing, Kalshi demo REST+WS clients, ESPN/BRef/injury/NWS feed
  adapters with provenance, two-estimator simulation, 10-gate policy at 75% (8/10),
  1-unit sizing, pre-registration, tamper-evident ledger, settlement from verified
  finals, analytics/report/dashboard/master-links, 5 GitHub Actions workflows.
  Verified locally: 12 unit tests pass; seed pipeline settles 3 paper trades
  (2W/1L synthetic) with ledger chain OK. No real-money path exists in code.
| S13 | Migrate order placement to CreateOrder V2 (`/portfolio/events/orders`) | Official-docs verification 2026-12-25 + unit tests pinning bid/ask mapping, dollar-string price, idempotency | **Implemented** (canonical client/exits/mock; legacy-body assertion test updated) |
| S14 | Live ingest must continue past Kalshi auth failure | Regression test: failing balance client still runs official sports ingest | **Implemented** (removed early return in `_live_ingest`) |
| S15 | Market upsert must preserve game linkage | Regression test: `game_id/market_kind` survive re-ingest | **Implemented** (ON CONFLICT DO UPDATE; duplicate ingest deleted) |
| S16 | Market-slate estimator B must be independent of the market (v1 used opposite-leg quote; disagreement≡edge, AGREEMENT failed 11/12 BETs) | Audit of committed DB + counterfactual recompute: new \|pA−pB\| 0.004–0.052 on the 10 traded matchups; mock E2E: AGREEMENT 44/44 under v2 | **Implemented as SH-STRAT-005 v2** (session sh20e0bddf): win-rate-logistic B, margin sigma=sd fix; v1 frozen as history |
| S17 | Exit hard-stop needs an absolute adverse-move floor (penny guard) | Trade 1 replay: $0.02→$0.01 exited −$1.25 with EV_now +$0.250; unit tests pin $0.02→$0.01 HOLD vs $0.40→$0.20 EXIT | **Implemented (exits v3)**; no effect on current open positions (entries ≥$0.21) |
| S18 | Never blind-SELL resting/unfilled orders | Trade 2 SELL 403 in limitations_log; unit test: resting trade → EXIT_DEFERRED_UNFILLED, status unchanged | **Implemented (exits v3)** + order-status refresh helper |
| S19 | Report realized PnL must include closed exits; provenance banner per-source | Regenerated report: realized −$1.25 now in headline (was $0.00); MIXED banner replaces false SYNTHETIC label on demo trades | **Implemented** (reports.py, dashboard.py) |
| S20 | Collector transient-failure retry for ESPN/NWS | Unit test: timeout,timeout,200 → success attempts=3; HTTP 403 → attempts=1 | **Implemented** (collectors._fetch) |
| S16 | LIQUIDITY gate: 1e-9 epsilon on spread<=limit (cent spreads computed as ask-bid floats stored 0.06000000000000005 and failed a $0.06 limit) | Evidence: 44 rows in DB validation_gates (2026-12-26 snapshot via deep_analysis); unit tests pin artifact passes / 0.061 still fails in both validation evaluators | **Implemented & tested** (savehumanity/validation.py; tests/test_deep_analysis__sh3907b619.py). Twin float comparison in gates.py G09 flagged for #95 owner, not changed here. |
| S17 | RISK_LIMITS semantics: a 0-unit plan (EV below first priced tier) currently fails the hard gate, double-counting EDGE_EV's root cause (135/177 failures, 105 near-miss rejects affected in attribution) | Quantified by deep_analysis gate ablation; decision replay NOT yet run | **Queued — needs pre-registered -v3 semantics + owner sign-off.** Replay stored signals under both semantics; BET/REJECT outcomes must be identical, only pass fractions/reasons may change. Never edit frozen specs in place. |
| S18 | Kalshi series->category coverage: extend prefix map from ingested demo titles (Other was 40.76% of 26,219 markets) | deep_analysis category_coverage: remapped Other = 1.15%; regression tests pin NBA/NFL/NCAA mappings unchanged | **Implemented & tested** (savehumanity/config.py; stored rows self-heal on next ingest via upsert category refresh). Remaining ~1.15% = KXQUICKSETTLE novelty + city-suffix snow long tail. |
| S19 | Read-only deep_analysis as a standing cycle step (gate ablation + Wilson-CI rankings + calibration + time-price buckets) | Runs in ~2s over 640,941 ticks; DB opened mode=ro (hash-unchanged test) | **Implemented & tested** (savehumanity/deep_analysis.py). Recommend wiring into the canonical daily workflow by the #71 consolidation owner; not added here to avoid workflow-scope overlap. |

## Session arena/b43229d2 (2026-12-28, claim #195)
- IMPLEMENTED: Dashboard shows latest-per-game / latest-per-signal only (defect #188) with all-history totals printed alongside — repeated pipeline cycles no longer repeat headline rows.
- IMPLEMENTED: Canonical cycle persistence rewritten (#182): never rebase the binary DB; fresh whole-file commit on latest origin + TEXT-ONLY fallback + DB workflow-artifact upload + `data/ledger_export.jsonl` text mirror + read-only demo-order reconcile step.
- TESTED: Seed E2E (8 signals, 0 bets by PROVENANCE design, ledger verified); dashboard dedup regression tests; YAML + embedded bash syntax validated.
- OPEN (needs owner/Actions): reconcile run 52013461482 demo orders vs DB before next live dispatch (#182); RISK_LIMITS 0-unit-plan pass semantics (deep_analysis Q1, pre-register -v3 if adopted); persist live NWS revisions (canonical weather table is seed-only to date).

## Session arena/2b67ba44-savehumanity (2026-12-28) — suggestions implemented / queued
| ID | Suggestion | Evidence | Status |
|----|-----------|----------|--------|
| S21 | Replace frozen-count tests with artifact invariants (records == gate-evaluations artifact rows; settled set grows with finals; registry volatile = run-output paths) | 3 previously-failing tests now assert invariants and pass as data grows (17 records, 12 settlements on 2026-12-28) | **Implemented & tested** |
| S22 | Standing read-only session report: two-book separation, stale-resting detector, gate repair counterfactual, seconds-to-close deciles, decided-market guard (ticker game-date, not Kalshi expiration deadline) | `savehumanity/session_analysis__sh2b67ba44.py` + `reports/SESSION_2026-12-28__sh2b67ba44__TRADE_ANALYSIS.md`; generator unit tests pin DB read-only | **Implemented & tested** |
| S23 | Reconcile DB/demo book vs ledger book and settle/exit the 7 past-date resting trades from verified finals (P0) | Report Q1; resting statuses persist in DB snapshot while games Dec 26–27 are decided | **Queued — needs demo order-status read + ESPN/NBA finals join (Actions egress)** |
| S24 | Decide AGREEMENT-as-hard-gate vs Low-tier mitigation in a pre-registered v3 (all 10 current DB trades failed AGREEMENT) | Entry disagreement 0.167–0.522 on every BET | **Queued — pre-registration required, do not edit frozen specs** |
| S25 | Exclude series-initialization ticks (from_price=$0.00) from ≥$0.10 jump detection/news attribution | Top jumps in price_moves are 0.00→0.995 artifacts with NO_NEWS_FOUND | **Queued — price_tracker owner** |
## Session arena/22b68fa5-savehumanity (2026-12-28, claim [#274](https://github.com/bendiggity33-byte/SaveHumanity/issues/274)) — fee-aware P&L

Scope: measure whether the fee-free P&L convention distorts ROI, using Kalshi's
published fee rule. No settlement, exit, or sizing rule was changed (frozen
pre-registrations). No order was placed. Demo only.

| # | Suggestion | Test | Verdict |
|---|---|---|---|
| S26 | Implement Kalshi's **published** taker/maker fee rule (round-up to the centicent, series multiplier M, maker default 0) as one canonical module | `savehumanity/kalshi_fees__sh22b68fa5.py` checked against **every row** of the primary PDF fee table (fetched 2026-12-28, "effective July 7, 2026"); 40 offline tests; mutation check: a wrong rate and a wrong rounding mode each fail 4+ tests | **Implemented & tested** (additive; not yet wired into settlement) |
| S27 | Check that the EV gate's fee assumption matches the published formula | `staking.ev_per_contract` = `p − price − 0.07·price·(1−price)`. This equals the official taker rule before round-up (round-up adds < 0.0001 per order). | **Verified — no change needed** |
| S28 | Check the legacy paper ledger's arithmetic against the official rule | 86 settled TRADE records in `data/LEDGER.jsonl`: **0** fee mismatches and **0** P&L mismatches (tol $0.0001). The arithmetic is right; the 80 real-ticker picks are still paper and ineligible (see a257281c eligibility rules). | **Verified** (`reports/FEE_PNL_AUDIT__sh22b68fa5.md` §4) |
| S29 | Quantify the fee-free convention on REAL demo rows | 2 realized real-demo trades. Gross **−$0.5900** (ROI −12.19%). Fee-adjusted, taker upper bound: **−$1.0532** (ROI −21.76%). Drag **−9.57 pp**. Penny-entry trade #1 alone: −50.00% → −60.33%. n=2, so this is a measurement, not evidence of edge. | **Measured** |
| S30 | **Propose** `SETTLEMENT-FEE-AWARE-v2`: keep gross P&L and add `fees_usd` and `net_pnl_usd` beside it. Settlement and exits would charge the taker fee on the entry fill (and on the exit fill for early exits). No settlement fee. | Acceptance tests: (a) v1 gross values unchanged for all existing rows; (b) v2 net equals `net_binary_pnl` for every settled row; (c) the DB migration is additive; (d) a pre-registration entry is written before any v2 row is produced. | **Queued — NOT applied.** Needs owner/integration ratification as a new pre-registered version. |
| S31 | Verify the fee on **real demo fills**, not just the formula. Read-only `GET` of portfolio fills for the 10 demo `kalshi_order_id`s from an Actions run, then compare the exchange-reported fee with `taker_fee_usd`. | Needs read-only demo auth in Actions (secrets present for the canonical workflow). Read-only; no orders. Predicted-vs-realized fee is already listed in `reports.py` ~L572. | **Queued — next session with Actions access** |
| S32 | Store the **fill role** (maker or taker) and the realized fee per order. Today the DB cannot tell maker from taker, so fees are reported as a taker upper bound and a maker-multiplier-1 scenario. | Schema-additive column; test that reconciliation reproduces S29 exactly once the role is stored. | **Queued** |
| S33 | Break-even table: a one-contract taker buy at price P needs win probability ≥ P + fee. At 2¢ that is 2.14%; at 50¢ it is 51.75%; at 95¢ it is 95.34%. Cheap contracts pay the largest fee as a share of stake (about 7.0% at 2¢, 3.5% at 50¢). | Computed from the official rule, §5 of the audit report. | **Implemented (report)**. Use in the next pre-registered gate review. |

Next checkpoint for this line of work: S31 (fill-level fee verification) is the only item that can confirm the taker-upper-bound assumption against real exchange data. Everything else here is formula-level or arithmetic-level.
