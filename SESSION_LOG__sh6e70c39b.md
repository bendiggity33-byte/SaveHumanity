# Session log — arena/6e70c39b-savehumanity (DEFECT #188 fix + INCIDENT #182 reconciliation)

**Branch:** `arena/6e70c39b-savehumanity` (base `750ec4a`) · **Claims:** [#197](https://github.com/bendiggity33-byte/SaveHumanity/issues/197) (defect #188), [#196](https://github.com/bendiggity33-byte/SaveHumanity/issues/196) (incident #182)
**Date:** 2026-12-26/28 UTC (GitHub timestamps authoritative; sandbox clock drifts)

## DEFECT #188 — dashboard headline repeats seed rows 7× (FIXED, PR #200 merged)

Root cause (verified): the canonical pipeline appends one `simulations`
row per cycle per game (audit trail). Main DB held 13 rows for each of
the same 4 SEED games; `generate_dashboard` rendered the latest 30 →
28 headline rows, the same 4 games repeated 7× (reproduced locally:
committed `docs/index.html` had 30 SEED mentions).

Fix (`savehumanity/dashboard.py` only): headline = latest simulation per
`game_id`; projections/bets display = latest signal per
`(game_id, ticker, strategy_id)`. Raw "signals evaluated" count and
`dashboard_data.json` count semantics preserved (full COUNT). DB history
untouched; no hand-regenerated docs committed — the canonical cycle
regenerates `docs/` every run, so the fix propagates on the next landed
cycle. Verified against a copy of the real main DB: each SEED game now
appears exactly once. Tests: `tests/test_dashboard_dedupe__sh6e70c39b.py` (3).

Not touched: other trees' docs publishers (`sh_arena8804f45e`), pipeline
insert behavior, workflows (#88 owns consolidation).

## INCIDENT #182 — reconciliation of lost live run 52013461482 (VERDICT: CONFIRMED)

Run `52013461482` (dispatched 2026-12-26T21:47:29Z — the concurrent
dispatch from session sh909f6a0c) placed demo orders but lost its
artifacts. This session built a read-only reconciliation path
(`scripts/reconcile_demo_orders__sh6e70c39b.py`, GET-only, dispatch-only
workflow `reconcile-demo__sh6e70c39b.yml`) and ran it twice from Actions
egress (sandbox TLS-EOFs to Kalshi demo):

- v1 (run 52195565724): page-1 listings surfaced 4 candidate `sh-`
  orders in-window, but `executed` was cursor-truncated → completeness
  inconclusive. Lesson recorded: never verdict on truncated listings.
- v2 (run 52195745299): full cursor pagination — 1,143 executed / 12
  pages + 4 resting + 24 canceled, auth ok, `pagination_complete: true`,
  0 errors. **Verdict: CONFIRMED_UNRECORDED_CANONICAL_ORDERS.** Exactly
  four canonical `sh-` orders executed 2026-12-26T21:57:43–46Z
  (TORORL-26DEC26, INDDEN-26DEC27, CHAATL-26DEC26, CHAMIA-26DEC27);
  none exists in main DB by order id or client id. Full evidence:
  `reports/INCIDENT_182_RECONCILIATION__sh6e70c39b.md` +
  `data/reconcile_demo__sh6e70c39b.json`.

Recommendations handed to owners (not self-executed): ledger-append the
4 orders (integration owner; main DB not edited here), persistence-path
fix + live-cron pause decision + pre-trade reconciliation pre-flight
(#88 workflow owner). #102's general audit untouched (coordination
comment posted).

Side note for #165/#134: live verification of the #134 injury fix is
still pending a landed canonical live cycle; #182's no-blind-redispatch
advisory applies until #88/integration acts. A landed scheduled cycle
with the fix will self-evidently show `injury_report_pdf` from an
ak-static URL (or honest `injury_report_landing_html`).

## Tests

New: dashboard dedupe (3) + reconcile v2 (8) — all pass. Full suite:
green except (a) registry-current treadmill (regenerated at commit),
(b) PRE-EXISTING time-bomb in another tree's
`tests/test_market_slate_signals__sh685652bf.py::test_leg_code_and_rfc3339_helpers`
(asserts 2026-12-27T21:30Z is in the future; sandbox clock has passed
it) — flagged here, not edited (other session's file).

## Process notes

- Workflow files must exist on the default branch to be dispatchable:
  merge tooling to main first, dispatch with a `target_branch` input so
  evidence commits land on the session branch, not main.
- Shared DEMO account: 1,143 executed orders fleet-wide; incident
  attribution keys on canonical `sh-` client-id format + narrow
  timestamp window, never on "absent from canonical DB" alone.
