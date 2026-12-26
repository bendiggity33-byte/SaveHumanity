# Order-path safety fixes — session arena/3615704a-savehumanity

Scope (claimed on issues #109, #110, #111): the Kalshi **demo** order path only
(`staking.py`, `kalshi_client.py`, `pipeline.py` order block, the matching order
block in `market_slate.py`, `settlement.py`, tests). Shared reports, dashboard,
and P&L aggregation (#108) were **not** touched.

Demo only. No code path in this change can reach a non-demo host, and
`ALLOW_REAL_MONEY` stays `False`.

## Root causes found (code, not assumptions)

| Issue | Root cause in the base commit `9be0c00` | Fix |
|---|---|---|
| #109 3,000 contracts at $0.005 | `contracts_for_units(units, unit_usd, price)` sized at the **raw** signal price (0.005 → 2,000 contracts per $10 unit), while the order was sent at `round(price*100)` = 1 cent. Sizing and sent price disagreed, so the real cost could differ from the stake. | `staking.order_plan`: whole-cent limit = `floor(price*100)`; contracts = `floor(units*unit_usd / limit)`; `units` clamped to `max_units_per_trade` (1.0); invariant `cost <= stake`. Sub-cent prices are untradable. |
| #109 settled without a sent order | `settle_ready_trades` settled any open-status trade whose game was verified final, including `placed_local` rows that never reached Kalshi. | Settlement requires `kalshi_order_id` present and `status != 'placed_local'`. |
| #109 no ORDER_ATTEMPT audit | The ledger recorded only successful `demo_order` rows. | `order_attempt` is appended before every send; `order_failed` / `order_skipped` / `order_skipped_geo` record every refusal. |
| #111 invalid_price on 0.5450 | A half-cent limit is off the market's price grid. Kalshi's docs state valid prices are on each market's `price_ranges` grid and that whole-cent prices are valid in every price structure ([Kalshi, Subpenny Pricing](https://docs.kalshi.com/getting_started/subpenny_pricing)). `place_order` accepted any value and only checked the 1..99 range. | `place_order` rejects non-integer and boolean cents locally, before any request. Callers send whole cents only. |
| #110 geo 403 repeated | Each signal re-attempted the same restricted class; the error body was dropped from the exception message (only `HTTP 403 …` was kept on the mock path). | Geo 403s are detected (`geo_restricted_categories`), logged once per run as a limitation, and every later order in the restricted class is skipped and logged (`order_skipped_geo`). Unparseable geo messages fail closed. Weather and crypto are not blocked by a sports-only restriction. |

Evidence for the #109 numbers: the issue audit in `arena/32ab3ab8`
(`reports/SESSION_32ab3ab8_AUTH_AND_LEDGER_AUDIT.md §4b`), summarized in #109.

## Verification performed

- `pytest tests -q` on a clean venv: all tests pass, including 410 collected order-safety
  cases (13 functions) in `tests/test_order_safety_3615704a.py`. Includes a parametrized property
  check over 396 (units, price) pairs that cost never exceeds the stake and that
  the size is computed from the sent price.
- An end-to-end test drives the real `pipeline._emit_signal` order block with a fake
  transport that returns the geo 403 for sports tickers. It confirms: one send
  for the sports class (no retry), a second sports signal skipped without a send,
  a weather order still sent, and the ledger entries above.
- Settlement tests were updated so fixtures represent **sent** orders. A new test
  confirms unsent and `placed_local` positions never settle.
- `file_registry.json` regenerated with `savehumanity.ids.write_registry` (its own
  integrity test requires this after any source change).

## Not verified here (limitations)

- **Live demo behaviour is not verified from this sandbox.** Egress is limited to
  GitHub/npm/PyPI, so Kalshi cannot be reached. The fixes are verified offline
  against the documented request shapes and fake transports only.
- Sports orders from the GitHub Actions runner are geo-restricted (#110). This
  change stops the repeated attempts but does not lift the restriction. A
  jurisdiction decision is needed for manual review.
- `exits.py` still rounds sell prices with `round(price*100)`. It produces valid
  whole cents, but it has not been reviewed against the price grid. Flagged for the
  exits owner.
- #108 (synthetic `(SYN)` picks counted in realized P&L) is unclaimed and still open.
- `file_registry.json` is a shared output. Other sessions editing source files will
  need to regenerate it again, so expect a merge conflict to resolve by regeneration.

## Additional verified items (same session)

- **Read-only Kalshi DEMO auth check passed on this branch.** The
  `Kalshi DEMO read-only auth check` workflow (repo secrets, `GET /portfolio/balance`
  + exchange status only, no orders) returned `authenticated: true` at
  `2026-12-26T21:27:53Z`. Sanitized result committed at
  `data/auth_checks/latest_auth_check.json` (commit `2c20dab`). Actions run
  `52011100610`.
- **Pages deploy workflow fixed.** `deploy_dashboard__sh05e56a7778408887.yml` had
  `environment:` at the workflow root, where `steps.*` is not valid. GitHub rejected the
  whole file, so every push logged a 0-second "workflow file issue" failure. The block
  now sits inside `jobs.deploy`. The file parses; the workflow itself runs only on
  `main` pushes or manual dispatch. GitHub Pages is already enabled with
  `build_type: workflow` (checked via `gh api repos/.../pages`).
- CI on head commit `f87598f`: `tests` and `CI — tests (no Kalshi/secrets needed)` both pass.
- Registry regenerated again after the workflow edit (`file_registry.json` hashes workflow files too).

## Reconciled with main (merge, session arena/3615704a)

`main` gained parallel implementations of #109 / #110 / #111 while this PR was open.
The PR was reconciled onto them rather than duplicating them. Final ownership:

| Concern | Lives in (merged) |
|---|---|
| Tick-grid price snapping, `yes_price_dollars` / `price_ranges` (#111) | `main`: `kalshi_client.place_order` |
| Integer whole-cent check on the legacy `yes_price_cents` path (#111) | this PR: `kalshi_client.place_order` |
| Geo 403 classifier `is_geo_restriction`, `GeoRestrictedError` (#110) | `main` |
| Run-level geo circuit breaker `summary["geo_blocked"]` (#110) | `main` (pipeline) |
| Settle-only-if-sent `was_order_sent` (#109) | `main`: `settlement.py` |
| **Sent-price sizing `order_plan`** (whole-cent limit, cost <= 1-unit stake, sizing at the price actually sent) | this PR: `staking.py`, used by `pipeline.py` and `market_slate.py` |
| `ORDER_ATTEMPT` ledger row before each send | this PR: `pipeline.py` |

Changes from the earlier version of this PR that were dropped in the merge:

- My category-level geo breaker was removed. `main`'s run-level breaker is
  fail-closed and simpler, but it also pauses **weather** orders for the rest of the
  run after one sports 403. Category-level refinement is a possible follow-up. It is not
  implemented here.
- My settlement SQL filter was removed. `main`'s `was_order_sent` rule is kept.
- `contracts_for_units` is **legacy**: `main`'s tests pin its raw-price behavior as a
  reproduction. The live order paths no longer call it. A test asserts this.

Verification after the merge: full suite green on a clean venv (merge commit on this
branch), including `main`'s own `test_defects_108_111` and registry tests.
