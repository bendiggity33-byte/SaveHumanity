# SESSION LOG — sh9d9fab98 (Kalshi GitHub 4.0)

- Branch: `arena/9d9fab98-savehumanity`, base `0138910` of `main`.
- Claim: issue #296. Coordination respected: #294 owns demo read-host routing
  + settled_history GET + leaderboard refresh; #295 owns pipeline tick
  freshness/forecast replay; #262/PR #270 owns the settlement bridge;
  #280/PR #292 own the settled gate sweep. This session touched none of those
  lanes (no routing, threshold, gate or settlement-write changes).
- Directive stance: the repo already contains ~30 parallel implementations of
  the same spec. Rather than adding another, this session fixed one concrete
  unclaimed defect in the canonical system (#277 remainder) and added one
  read-only audit that recomputes the numbers every ROI claim depends on.

## What was found (canonical DB @0138910, read-only)

Headline (`reports/KALSHI4_9d9fab98__SETTLEMENT_EXPOSURE_AUDIT.md`,
`data/kalshi4_9d9fab98__settlement_audit.json`, DB SHA-256 `50cfeb7240e2d6e4…`):

- 19 `kalshi_demo` trades: 2 closed (PnL **-$0.59**), 15 `executed`, 2 `resting`.
- Open exposure **$67.47 / 7.0 units**; **9 open trades are overdue** (event
  date Dec 26–28, still executed/resting on Dec 29).
- **0** open trades settleable from a Kalshi resolution; **0** have a
  `games` final; `settlements` table = 0 rows. `market_resolutions` has 600
  rows but **none for any traded ticker** — the resolver universe does not
  cover KXNBAGAME, and `games` finals exist only for the 2 fictional SEED
  fixtures. Settlement starvation is therefore structural, not a gate issue:
  with 2 settled trades (< 30 required) every ROI/leaderboard cell must stay
  PROVISIONAL.
- **Duplicate open exposure (flagged, not adjudicated):**
  `KXNBAGAME-26DEC29MIADAL-MIA` is open twice (executed 10 @ $0.47 +
  resting 5 @ $0.47), and the same event also carries
  `KXNBAGAME-26DEC29MIADAL-DAL` no @ $0.45 resting — note MIA-yes and DAL-no
  are the *same* economic direction (complementary legs), so the event has
  stacked same-direction exposure, not a hedge. Whether the resting row is a
  partial-fill shadow of the executed row needs the demo order-status read
  (#182/#88 lineage, L27/L33) before anyone books or releases it.
- Simulations (#277): 56 rows = 8 distinct payloads (48 pre-#275 duplicates
  remain in-table); only 4 of 41 games (the seed fixtures) have persisted
  simulations — all 37 slate games have none.
- Markets coverage is NOT the bottleneck: 37,472 rows, `Other`/null only
  0.46%. NBA 13,793 · NFL 5,529 · Crypto 3,822 · Finance 2,792 ·
  Weather 687 · Economics 1,070 · Commodities 330 · Politics 47 ·
  Tech/Science 9. The collection universe covers the directive's categories;
  the tradable/settled universe does not yet — that gap is settlement &
  strategy coverage, not ingestion.

## What was implemented

1. **Slate-simulation persistence (#277 remainder)** — `savehumanity/market_slate.py`:
   new `persist_slate_simulation()` writes each SH-STRAT-005 Monte Carlo to
   the `simulations` table (leg-team scale recorded in `notes`) before the
   gate decision, with the same exact-numeric (<1e-12) dedupe semantics as
   the merged pipeline #275 fix. Counters: `slate_simulations_persisted`,
   `duplicate_simulations_skipped`. No strategy/threshold/gate change;
   historic slate games are not backfilled (their ratings inputs are gone).
2. **Read-only settlement/exposure audit** — `savehumanity/kalshi4_9d9fab98.py`
   (stdlib only, DB opened `mode=ro`): per-trade event-date parse from the
   Kalshi ticker, age/overdue, resolution presence, `games`-final join via
   `markets.game_id`, duplicate-ticker-side and same-event multi-leg flags,
   exposure; #277 duplicate/coverage counts; markets category coverage;
   verdicts. CLI writes the JSON + Markdown above. A `games` final is
   explicitly NOT treated as a Kalshi settlement.
3. **Scheduled audit workflow** — `.github/workflows/kalshi4-9d9fab98-audit.yml`
   (daily + dispatch; commits audit outputs only, never the DB; cron becomes
   effective on the default branch after merge).

## Tests

- New: `tests/test_kalshi4_9d9fab98.py` — 8 tests: ticker-date parsing,
  synthetic-DB audit flags/headline/sim-counts, read-only DB hash invariance,
  CLI output files, `persist_slate_simulation` insert→duplicate→distinct,
  and an end-to-end `evaluate_market_slate` run proving sims persist and a
  deterministic rerun adds none. **8/8 pass.**
- Regression: market_slate signals, pipeline, pipeline-seed, slate-decided
  guard, market-linking, no-secrets suites pass unchanged. Full suite was
  green at base (run 2026-12-29, exit 0); re-run before merge.

## Flagged for review

- **L-9D9FAB98-1** Duplicate MIA open exposure (above) — needs demo
  order-status reconciliation; do not release/book from DB state alone.
- **L-9D9FAB98-2** Historic duplicate simulation rows (48) remain; deleting
  rows from the tracked DB was deliberately NOT done in this PR (destructive,
  binary-diff). A copy-only dedupe migration (keep MIN(id) per payload) is
  proposed in SUGGESTIONS as S-9D9FAB98-2 for the DB owner.
- **L-9D9FAB98-3** Sandbox egress reaches only github/pypi (Kalshi/ESPN/NWS
  TLS-EOF), so no live collection was possible locally; live paths run in
  Actions (existing cycles + this session's audit workflow). Numbers above
  are from the committed DB fingerprint, fully reproducible offline:
  `python3 -m savehumanity.kalshi4_9d9fab98`.

## Checkpoint / next highest-value steps

1. Merge the settlement bridge (#262/PR #270 lineage) + extend resolver
   coverage to traded series (KXNBAGAME) — unblocks all ROI.
2. Reconcile the duplicate MIA rows against demo order status.
3. Let slate sims accumulate under the new persistence, then rerun coverage
   counts from this audit; only then revisit gate-count ROI (needs ≥30
   settled — currently 2).
