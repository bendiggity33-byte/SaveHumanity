# INCIDENT #182 — Reconciliation report (session sh6e70c39b)

**Incident:** [#182](https://github.com/bendiggity33-byte/SaveHumanity/issues/182) — live canonical run `52013461482` (dispatched 2026-12-26T21:47:29Z) executed but its artifacts were lost on push failure (binary DB in git + many writers → rebase impossible → 8 attempts failed).
**Claim:** [#196](https://github.com/bendiggity33-byte/SaveHumanity/issues/196) · **Method:** read-only signed GET listing of the shared Kalshi DEMO account from GitHub Actions egress (sandbox cannot reach Kalshi demo: TLS EOF).
**Tooling:** `scripts/reconcile_demo_orders__sh6e70c39b.py` + dispatch-only `reconcile-demo__sh6e70c39b.yml` (GET-only; no placement code path exists in the script — test-enforced in `tests/test_reconcile_demo__sh6e70c39b.py`).

## Evidence runs

| Run | Script | Result |
|---|---|---|
| [52195565724](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52195565724) | v1 (page-1 listings) | Surfaced 4 candidate `sh-` orders in-window; executed listing truncated (`cursor_present: true`) → inconclusive on completeness |
| [52195745299](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52195745299) | v2 (full cursor pagination) | **Complete**: 1,143 executed (12 pages) + 4 resting + 24 canceled, 0 errors, auth ok, `pagination_complete: true` |

Evidence JSON: `data/reconcile_demo__sh6e70c39b.json` (v2, generated 2026-12-28T00:33:43Z; v1 preserved in git history at commit `fe5a68c1`).

## Verdict: CONFIRMED_UNRECORDED_CANONICAL_ORDERS

Four canonical-pipeline orders (`sh-<20 hex>` client ids — the exact format of `trades.client_order_id` in the repo DB) were executed on Kalshi DEMO at 2026-12-26T21:57:43–46Z, i.e. ~10 minutes after the lost run's dispatch, inside the narrow incident window [21:47Z, 22:47Z]. **None of the four appears in `data/savehumanity.db` on main** (diffed against both `kalshi_order_id` and `client_order_id`; zero recorded in-window orders):

| # | Created (UTC) | client_order_id | Kalshi order_id | Ticker | Status |
|---|---|---|---|---|---|
| 1 | 2026-12-26T21:57:43.104Z | `sh-55f07a68ae2207de7d85685c` | `01a2b45c-13d8-742e-b85c-e95cdfecd2d1` | KXNBAGAME-26DEC26TORORL-TOR | executed |
| 2 | 2026-12-26T21:57:43.334Z | `sh-bb07ca9f9a7e8af2aaa54c80` | `01a2b45c-13d8-710c-a99f-529bead72e09` | KXNBAGAME-26DEC27INDDEN-IND | executed |
| 3 | 2026-12-26T21:57:46.326Z | `sh-62f0d90753390ae20c7ed7d4` | `01a2b45c-1f90-7a17-8072-4d4552d66403` | KXNBAGAME-26DEC26CHAATL-CHA | executed |
| 4 | 2026-12-26T21:57:46.508Z | `sh-0c8d3a19922adc76afda8497` | `01a2b45c-1f90-7310-91c7-22b3233c8f09` | KXNBAGAME-26DEC27CHAMIA-CHA | executed |

These are the lost run's placements. Their games (Dec 26/27) have long since resolved on Kalshi DEMO, so the residual risk for *these tickers* is closed — but the repository's trade ledger, PnL, and settlement records permanently lack four executed demo trades unless they are appended.

### Duplicate-order observation (facts only)

The main-DB resting trades include the same two tickers as rows 3–4 (CHAATL-26DEC26 and CHAMIA-26DEC27) under *different* `sh-` client ids from earlier recorded cycles. Demo-side, both sets of orders executed. The lost run's DB snapshot therefore either predated those recordings or its dedup read didn't cover them; the exact mechanism is not provable from surviving artifacts (the run's logs/artifact are lost) and is **not claimed** here.

### Not the lost run (context)

- One other-system order executed inside the window: `S65-8aa3263eb7e1-N2-574a787f-H16` (KXHIGHAUS-26DEC26-T71, 22:00:46Z) — a weather system of another fleet tree sharing the demo account.
- 23 further post-window orders (Dec 26 23:00Z → Dec 27 21:02Z) carry other systems' prefixes (`T115-`, `MAX27-`, `S65-`, `ARENA-`, `KL24V3`, …) plus one empty-client-id resting order. The DEMO account is shared fleet-wide (1,143 executed orders to date); "unrecorded in canonical DB" for those is expected and out of incident scope.
- `positions_tickers` empty in both runs despite 4 resting orders — parser/shape caveat noted; resting-order listings (the authoritative source here) were complete.

## What remains for the integration / workflow owners

1. **Ledger append (integration owner; deliberately NOT done in this claim):** append the four orders above as executed demo trades with their real Kalshi order ids so PnL/settlement history is complete. Main DB is a shared output and the binary-DB merge hazard is this incident's root cause — this session does not edit it.
2. **Persistence path (#88, canonical workflow consolidation):** the binary-committed DB + multi-writer main still loses artifacts whenever rebase cannot resolve. Recommended fix classes from #182 stand: serialized single writer, or append-only text ledger with rebase-friendly retries. Until then every live cycle can silently lose (now: loudly fail) its artifacts while its orders persist demo-side.
3. **Cron decision (#88 / human):** the daily 07:15Z live cron and any manual live re-dispatch re-expose the duplicate-order hazard in the interim. This session recommends pausing live-mode scheduling until (2) lands, and adding a pre-trade reconciliation pre-flight (this script's diff, run inside the cycle) so a lost-artifact cycle can never re-place orders blind. Decision belongs to the workflow owner.
4. **#102 coordination:** general trade-integrity audit remains with arena/25d88863; this report is the incident-window evidence pack for it.

## Verification limits (honest)

- The lost run's own step logs are unrecoverable (storage EOF per #182); order attribution rests on timestamp (dispatch+10min cluster) + canonical client-id format + absence from every landed DB state.
- Settled outcomes/PnL for the four orders are not in this evidence (order listing only, no fills/settlement fetch) — the ledger append in (1) should pull fills from Kalshi DEMO before recording PnL. Do not fabricate them.
