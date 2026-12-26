# Session arena/0b44cda2 — Defects #108–#111 fixed in canonical package

Branch: `arena/0b44cda2-savehumanity` (base `9be0c008` of main). Claim: Issue #123.
Scope deliberately avoided everything claimed by parallel sessions
(gate taxonomy #95, Tier-B provenance #97/#116, workflow consolidation #71,
other agents' branch-local files). All work below is in the maintained
`savehumanity/` package + one new test file. **Kalshi DEMO only** — no
real-money path exists (`ALLOW_REAL_MONEY=False`); no secrets were present
or used in this sandbox.

## #108 — Synthetic picks counted in settled P&L → excluded everywhere

- `savehumanity/reports.py`: new `is_synthetic_trade()` (ticker `-SYN-`/`(SYN`,
  or source containing `seed`/`synthetic`/`mock`). `_trade_stats`,
  `_category_ranking`, `_pnl_correlations`, `_rankings_report` now compute
  performance on real trades only; synthetic settled trades are counted in a
  separate audited bucket (`synthetic_excluded: {n, pnl}`) printed in the
  portfolio summary as *"Synthetic settled EXCLUDED from PnL (#108)"*.
- `savehumanity/analysis.py`: `is_synthetic_record()` splits fixture records
  out of `analyse_trades()` before any aggregate (ROI by strategy/event,
  calibration, rankings, suggestions); fixtures appear only under
  `synthetic_excluded`.

## #109 — 3,000 contracts @ $0.005, settled with no ORDER_ATTEMPT

- `savehumanity/staking.py`: `contracts_for_units()` now hard-caps contracts
  (`DEFAULT_MAX_CONTRACTS_PER_TRADE=500`, overridable; pipeline passes
  `Config.max_contracts_per_trade=500` in `config.py`). At $0.005 a 1-unit
  stake now buys ≤500 contracts, not 2,000–3,000. Normal prices unaffected
  (regression-tested: 1.0u @ $0.50 = 20 contracts).
- `savehumanity/settlement.py`: `was_order_sent()` — settle-only-if-sent.
  Blocked signature: `source='kalshi_demo'` + local-only status + no
  `kalshi_order_id` + `placed_at IS NULL` (the canonical pipeline stamps
  `placed_at` and requires an exchange `order_id` before inserting a live
  trade row, raising otherwise — so this gate is defense-in-depth for
  hand/legacy inserts). Blocked trades are skipped and logged once per
  ticker in `limitations_log`. Mock rows and rows with a placement stamp
  still settle (preserves merged-main semantics in
  `tests/test_open_position_statuses__sh685652bf.py`).

## #111 — `invalid_price` 400 on $0.5450-style prices

Root cause (verified against current Kalshi API references): prices are
fixed-point dollar strings and **ticks vary per market** — each market
publishes `price_ranges` bands (tapered markets tick $0.001 below $0.10 and
above $0.90, $0.01 in between). Off-grid prices are rejected; integer-cent
rounding also destroys sub-cent precision.

- `savehumanity/kalshi_client.py`: `parse_price_ranges()`, `tick_for_price()`,
  `snap_to_tick()` (Decimal-exact). `place_order()` accepts
  `yes_price_dollars=` (preferred) and snaps to the market's band tick
  **before** sending; legacy `yes_price_cents=` unchanged.
- `savehumanity/kalshi_markets.py`: ingest now captures `price_ranges` JSON;
  `savehumanity/db.py`: idempotent migration adds `markets.price_ranges`.
- `savehumanity/pipeline.py` / `exits.py`: order entry passes raw YES-terms
  dollars + the market's stored `price_ranges` instead of
  `round(price*100)` cents.

## #110 — 403 geo-restriction retried every signal

- `kalshi_client.py`: `GeoRestrictedError` + `is_geo_restriction()` classify
  Kalshi's 403 ("Trading is not currently allowed in Washington on markets
  in Sports, Elections, …") on both the real and injected transports.
- `pipeline.py`: first geo-403 in a run trips a circuit breaker
  (`summary["geo_blocked"]`), logs **once** in `limitations_log`, and skips
  all remaining orders that run (`geo_skipped` counter). Signals are still
  logged as projections/rejections — research continues, no retry-loop.

## Verification (all offline; sandbox egress to Kalshi/NBA/ESPN is blocked)

- New `tests/test_defects_108_111__sh0b44cda2.py`: 12 tests covering the
  contract cap, settle-only-if-sent (blocked + sent + mock), SYN exclusion
  in both report stats and ledger analysis, tick lookup/snapping
  (0.5450 → 0.5500 on a 1¢ band; milli-precision kept on tapered bands),
  geo classification, and the pipeline circuit breaker (exactly 1 attempted
  order out of 2 gate-passing signals).
- Full suite: `pytest tests/ -q` — green except
  `test_file_registry_parses_is_relative_and_current`, which requires
  registry regeneration after any file change (regenerated as the last step
  of this session; see commit).
- Seed E2E (`--mode seed` into a scratch DB): 8 signals × 10 gate rows,
  0 trades (PROVENANCE hard gate fails on synthetic data by design),
  tamper-evident ledger chain written, reports/dashboard regenerated,
  SYN-exclusion row present in the trade report.
- `--mode auth-check`: correctly returns `authenticated: false` with
  "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set" — secrets exist only as
  GitHub Actions secrets (Issue #37, maintainer action). Live demo
  verification must happen in Actions, first run read-only.

## Flagged for review (not changed here)

1. `savehumanity/market_slate.py` still sends legacy `yes_price_cents=`
   (its callers/tests are another session's claimed scope, #106). Migrate
   it to `yes_price_dollars` + stored `price_ranges` next; until then its
   orders are limited to the 1¢ grid.
2. Geo-blocked categories can't trade from a Washington-region runner at
   all (#110) — the circuit breaker stops the spam, but sports demo trades
   need a permitted-region runner or that limitation stands.
3. Tier-B provenance (#97) and gate-taxonomy unification (#95) remain
   claimed by other sessions; the first live demo trade still depends on
   their preregistered decisions plus Issue #37 secrets.
4. ~46 accumulated workflows (#71, unclaimed) still race committing back;
   consolidation intentionally not attempted unilaterally here.

## Open questions this session surfaced

- Should the 500-contract cap scale with bankroll (it binds only <2¢ at the
  default $10 unit)? At a $100k bankroll a 1¢ price would legitimately want
  10,000 contracts/unit — revisit if bankroll scope changes.
- Do tapered-band (sub-cent) sports markets exist on the demo universe, and
  does `price_ranges` arrive on the markets listing or only per-market
  fetch? Ingest now stores it when present; first Actions run should log
  coverage (`markets.price_ranges IS NOT NULL` rate).
- With geo-403 circuit-breaking, should gate-passing signals during a
  blocked run be auto-replayed once a permitted region is available, or
  expire with their game? Current behavior: expire (prices would be stale).
