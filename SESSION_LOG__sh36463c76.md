# Session Log — arena/36463c76-savehumanity (2026-12-29)

Continuation of the "Kalshi github 4.0" directive (see
`SESSION_LOG__sh5b82e809.md` for the previous session, PR #330 merged
`4c825fcc`). Demo-only throughout; real money hard-disabled.

## Baseline at branch point (main `365aa9a`)
- DB: signals 297 (BET 21), trades 24, market_resolutions 4,160
  (600/series across the 5 full-game sports), games final 16.
- Branch pushed to remote so Actions could dispatch against it
  (`gh workflow run` 422s on an unpushed ref).

## Live cycle (run 52463068054, commit-back `e63655e`)
Dispatched `savehumanity-v4-cycle__sh4b843912` mode=live on this branch.
**All steps green** (auth-check → repairs → live → tournament → pytest →
commit-back), 12m02s. Summary highlights:

- `kalshi_authenticated: true`; markets fetched 4,806; errors [].
- Signals 54 new (total 351), **bets=2 accepted** (trades #25 MILOKC
  Dec29 @0.16×31 executed, #26 BOSCHI Dec30 @0.21×23 executed — the same
  tickers that returned HTTP 409 `order_already_exists` in the previous
  session now placed/recorded cleanly; no duplicates).
- Resolutions recorded 3,560; DB total 4,775 (KXNBAGAME 606).
- Resolution-settlement planner (dry-run, flag OFF): 8 planned, 0 skipped.
- `price_moves_flagged: 0` this run (prior run: 8) — movement variance,
  and the run checked out pre-fix code for the F6 change below.

## F6 float-edge fix (live paths)
`savehumanity/price_tracker.py` `detect_moves` compared
`abs(delta) < threshold_usd` in binary float: 0.60−0.50 =
0.09999999999999998 < 0.10, silently dropping exact-$0.10 moves from the
live ≥$0.10 alert feed (the sweep module was fixed in an earlier session;
the live path was flagged unaudited). Fixed with `- 1e-9` epsilon, plus
the same pattern in `savehumanity/deep_analysis.py` jump counting.
Regression test `test_exact_ten_cent_move_not_dropped_by_float_edge`
(0.50→0.60 established baseline must log exactly 1 move).
Research-only snapshot consumers (kalshi4/research_cycle/session_analysis
SQL on stored values) intentionally untouched.

## Category probe truth-up
`category_probe__sh41d75d7f` now records `read_base_url`/`trade_base_url`
(effective routed hosts) alongside the anchor `base_url`. Its default
(`KALSHI_DEMO_BASE_URLS[0]`) is already the read host post-split, so GETs
were correct; this only fixes reporting ambiguity.

## Frozen replay re-run (v2 spec, --allow-different-db, deviation logged)
Settled **57 signals / 15 distinct games** (was 51/14), all S1:

- Stored-BET ladder: n=11, net **−$0.30** on $26.01 cost (ROI −1.16%),
  p=0.996. The +$2.13 from the previous session has fully regressed to
  zero as one more settled BET resolved negative.
- Grid: 20/144 net-positive, **0 STABLE, 0 Bonferroni-significant**.
- Calibration: Brier model 0.1955 vs market 0.1967 (n=57 signals /
  15 games) — a tie; the earlier small model edge has also evaporated.
- Conclusion unchanged and firmer: **nothing is promotable; keep
  accumulating settlements toward ≥30 distinct games.** The emitting
  configuration remains frozen; no thresholds were touched.

## Verification
- Full local suite + targeted registry/integrity tests green on the
  merged tree (see PR for Actions runs: ci.yml incl. seed-smoke, tests,
  read-only auth regression).
- Live verification is via committed artifacts (`pipeline_summary.json`
  in `e63655e`) per L-5b5 — Actions logs unreachable from sandbox.

## Open carry-overs (unchanged owners)
- ≥30 distinct settled games target (15 now) — scheduled cycles accrue.
- Resolution-settlement APPLY flag stays OFF pending #182 reconciliation
  (L33) — planner dry-run only, now with lookahead guard (prior session).
- Sweep v2 dedupe methodology (F3/S27), settled-history price capture
  (L30) — other lineages; not touched here to avoid overlap.
