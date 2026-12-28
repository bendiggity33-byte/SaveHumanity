# Session log — arena/aff3a749-savehumanity (takeover completion of #108–#111 residuals)

**Branch:** `arena/aff3a749-savehumanity` (base `492786b`) · **Claim:** [#227](https://github.com/bendiggity33-byte/SaveHumanity/issues/227) (takeover of #123 residual scope; #123 stale since 2026-12-26T21:26Z)
**Date:** 2026-12-28 UTC

## Verification first (what was already landed)

Session sh0b44cda2 (#123) had already landed the core fixes on main —
verified by inspection + their test file `tests/test_defects_108_111__sh0b44cda2.py`:
- #108: `reports._trade_stats` excludes synthetic via `is_synthetic_trade`/`_real_settled_trades`.
- #109: `staking.order_plan` (sent-price sizing, 1-unit + contract caps) used by pipeline + market_slate; `settlement.was_order_sent` settle-only-if-sent guard.
- #110: `is_geo_restriction` predicate + pipeline per-run circuit breaker.
- #111: `kalshi_client` Decimal tick snapping + whole-cent-int enforcement; pipeline sends `yes_price_cents` from `order_plan`.

## Residual gaps fixed this session

1. **SYN detector prefix-token miss (#108):** both detectors required
   `-SYN-`/`(SYN`; a settled fixture ticker `SYN-T` escaped (this is
   exactly why #136's pin still xfails). Replaced with token regex
   `(?<![A-Z0-9])SYN(?![A-Z0-9])` in `reports.py:is_synthetic_trade` and
   `analysis.py:is_synthetic_record`. Words containing SYN (`SYNTH`,
   `ASYNC`) are not flagged; real tickers unaffected (tests pin both).
2. **Dashboard PnL aggregates (#108):** `dashboard.py` trades page summed
   settled/realized including synthetic fixtures. Now aggregates exclude
   them (listed, marked †, counted in an "excluded" note).
3. **Pipeline bankroll snapshot (#108):** `SUM(pnl_usd) WHERE settled`
   included synthetics. Now filtered through the same helper.

## Deliberately NOT changed (documented disagreements)

- `#109` legacy `contracts_for_units`: sh0b44cda2's pinned design keeps
  default cap 500 and raw sizing with `max_contracts=None` for
  reproduction (their tests pin `==2000` at $0.005/None). #136's pin
  (`<=250` at 0.25u) conflicts by design; live paths never call the
  legacy function (grep-verified: only research module
  `maxexec_c57367ad` calls it, not imported by pipeline). Left as-is.
- `#136` xfail pins (their file, untouched): the #108 pin now xfails for
  a *different* reason — its fixture inserts into `games` without
  NOT-NULL `away_team` (schema evolved) — so it can never XPASS until
  #136's owner repairs the fixture. Equivalent strict coverage lives in
  `tests/test_defects108_111__shaff3a749.py`. The #109 pin remains xfail
  per the design disagreement above.
- Exits path sends dollar prices snapped *nearest* by the client
  (half-tick ≤$0.005 either way; entries are whole-cent via order_plan).
  Accepted residual, documented here rather than churned.

## Tests

`tests/test_defects108_111__shaff3a749.py` (13 tests): detector shapes
(positive/negative), `_trade_stats` exclusion, dashboard aggregate
exclusion + † marking, pipeline snapshot source pin, order_plan caps +
sub-cent refusal, was_order_sent matrix, geo predicate, client
whole-cent wire format. Full suite: green except #225's claimed
league-coverage failure (pre-existing, other session).

## Still open (not this claim)

- #165/#134 live verification: no canonical live cycle has landed on
  main since the #166 fix (DB injury ingestions still pre-fix). Blocked
  on #88/#195 persistence work per #182 advisory — no live dispatch made
  this session.
- #182 ledger append of 4 confirmed orders: integration owner (main DB
  deliberately untouched here).
