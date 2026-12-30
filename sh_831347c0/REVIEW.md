# Eight-sport expansion review + fail-closed exchange reconciliation

- **Session / branch:** `arena/831347c0-savehumanity`
- **Base:** `2586e3f2a7c7ee9d1bac62f75fff9b83288580a8`
- **Coordination claim:** GitHub issue **#412**
- **Review date:** 2026-12-30 (UTC)
- **Trading performed:** **none** — no orders, cancels, offsets, or hedges
- **Credentials:** none read, printed, or used by this session; existing environment/secret handling is unchanged

## 1. Scope and concurrent-work decision

The board already had many overlapping eight-sport registry/model/guard lanes (#376–#411, PRs #390–#410). This session therefore did **not** add another ticker registry, probability model, emitting slate, or canonical pipeline hunk. It owns only the additive files listed below and addresses a distinct gap identified in the #377 review: remote order/fill/position proof was not fail-closed.

Owned files:

1. `savehumanity/exchange_reconciliation__sh831347c0.py`
2. `scripts/reconcile_exchange_positions__sh831347c0.py`
3. `tests/test_exchange_reconciliation__sh831347c0.py`
4. `sh_831347c0/REVIEW.md`

No canonical order path, sports registry, workflow, tracked DB row, shared report, master document, or `file_registry.json` was edited.

## 2. Measured eight-sport readiness at this base

The following is a **read-only measurement of this branch's tracked DB**, not a claim about newer main/PR snapshots. Stored `markets.category` labels are counted as stored; zero does not prove that no unclassified market exists. Series require title/rules evidence before mapping—no ticker is invented from a sport name.

DB SHA-256 before and after: `5a3c953f5c8084dd14519bcf07156c316737f21450b98b0d357da2c8a0a23358` (**unchanged**).

| Sport | Stored categorized markets | Distinct stored series | Stored games | Stored team stats | Readiness at base |
|---|---:|---:|---:|---:|---|
| NHL | 3,581 | 20 | 0 | 0 | Market research only |
| Soccer | 2,368 | 125 | 0 | 0 | Market research only; draw/tie rules essential |
| Tennis | 218 | 6 | 0 | 0 | Market research only; game/set/match rules needed |
| Golf | 0 | 0 | 0 | 0 | No categorized evidence in this base |
| MMA | 0 | 0 | 0 | 0 | No categorized evidence in this base |
| Cricket | 70 | 3 | 0 | 0 | Market research only; format/rules needed |
| Boxing | 0 | 0 | 0 | 0 | No categorized evidence in this base; draw/rules needed |
| Rugby | 0 | 0 | 0 | 0 | No categorized evidence in this base; draw/rules needed |

Canonical code at the base likewise has legacy full-game series/league prefixes and basketball/football-oriented game/stat models. **Market categorization is not trading coverage.** None of the eight has stored official games or team stats here, so none is ready for an emitting order path.

### Recommended expansion sequence

1. **Evidence before identity:** verify each series and its rules from official payloads; preserve explicit draw/tie legs. Do not infer `NO-A == YES-B` from two visible tickers.
2. **Research ingest only:** bounded per-sport market/resolution collection so NHL/soccer cannot crowd out smaller sports. Keep unknown sports explicitly `NO_EVIDENCE`.
3. **Official result/stat adapters:** add sport-specific schedules, results, and statistics with payload hashes and freshness. Do not force tennis sets, golf fields, fight methods, or cricket formats through NBA/NFL integer home/away scores.
4. **Rules-aware settlement:** implement and test win/loss/draw/tie, overtime, retirement/walkover, push, and void rules per market before settlement or exposure classification.
5. **Sport-appropriate research models:** calibrate out of sample and pre-register before any emitting strategy. Market count alone is not predictive evidence.
6. **Owner approval:** only then consider a separately frozen strategy and demo order path. Real-money trading remains hard-disabled.

For integration, choose **one** taxonomy/model lane and **one** rules-aware event-direction guard rather than merging all duplicate PRs wholesale. Preserve the legacy-cycle BET-only/side-flip fix and draw-aware settlement independently of that choice.

## 3. Local trade evidence requiring owner review

A separate read-only query of the same unchanged base DB found:

- **27 open local trades**;
- **10 open trades linked to non-BET signals:** IDs **18, 20, 22, 23, 27, 28, 29, 30, 31, 32**;
- **6 open side flips:** IDs **18, 20, 23, 27, 30, 32**;
- **0 open rows missing a local `kalshi_order_id`**;
- same-ticker mixed open sides on `KXNBAGAME-26DEC29LACIND-LAC`: trade **14 YES/executed** and trade **30 NO/resting**.

These are **local findings, not proof of exchange fills or current remote positions**. A resting order is not a position. This session placed, canceled, offset, and hedged nothing. Owner action should remain: pause the unsafe legacy path, obtain authenticated read-only evidence, and decide disposition manually—**do not automatically add an offsetting hedge**.

## 4. What the new reconciler proves

The additive module correlates three distinct evidence layers:

1. **Local intent:** trade → existing signal with exact `BET`, ticker, side, and strategy.
2. **Remote order execution:** local `kalshi_order_id` / `client_order_id` → remote order identity, direction, initial size, status, and targeted fills.
3. **Current exposure:** attributed filled quantity/direction → signed `position_fp` (positive YES, negative NO), with exchange-shard handling.

Important behavior:

- Resting zero-fill orders are `WORKING_ORDER_ONLY`, never called filled positions.
- Partial fills require a correlating partial position; executed local rows require exact fill quantities.
- Closed rows can attribute their own historical order but cannot mask a different open trade.
- Unknown local sources fail closed; only explicit mock/seed/synthetic/paper sources are exempt.
- Duplicate local order identities, order-ID conflicts, side flips, quantity mismatches, missing positions, and unknown remote exposure block a clean verdict.
- Only exact same-ticker+shard opposition is classified here. Cross-ticker event equivalence is deliberately left to verified-rules guards.
- Every local and remote order ID receives a targeted, paginated fills request up to an explicit bound; excess coverage is `INCONCLUSIVE`.
- Empty pages with cursors are followed; repeated cursors, page caps, malformed rows, and failed reads are not clean.
- Before/after `/exchange/user_data_timestamp` reads must match. Concurrent account activity makes the snapshot inconclusive.
- SQLite is opened `mode=ro` and hashed before/after. Reports use allowlisted fields; exception text, balance details, user IDs, raw account payloads, and credentials are not copied.

Official field references:

- [Get Orders](https://docs.kalshi.com/api-reference/orders/get-orders)
- [Get Fills](https://docs.kalshi.com/api-reference/portfolio/get-fills)
- [Get Positions](https://docs.kalshi.com/api-reference/portfolio/get-positions)
- [OpenAPI direction and signed-position definitions](https://docs.kalshi.com/openapi.yaml)

### Owner-run command

```bash
python scripts/reconcile_exchange_positions__sh831347c0.py \
  --db data/savehumanity.db \
  --out sh_831347c0/exchange_reconciliation.json
```

Use `--open-only` for a current-exposure-only scope. Default scope includes closed rows and marks unavailable historical evidence inconclusive rather than guessing.

Exit codes:

| Code | Meaning |
|---:|---|
| 0 | `COMPLETE` — requested evidence complete and no critical/inconclusive finding |
| 1 | `CRITICAL` — mismatch or unknown exposure requiring human review |
| 2 | `INCONCLUSIVE` — missing secrets, failed/incomplete reads, moving account snapshot, or missing historical evidence |

The CLI consumes `KALSHI_KEY_ID` and `KALSHI_PRIVATE_KEY` only when its owner explicitly runs it. It accepts no production URL or live-trading opt-in and has no order/cancel/hedge call path.

## 5. Verification performed

- **Focused offline tests:** **41 passed**.
- **Adjacent order/reconciliation/demo-host/DB/security tests:** **447 passed**.
- **Ruff:** clean on all three new Python files.
- **Py-compile:** clean.
- **Full repository suite:** **1,872 passed, 1 skipped, 1 xfailed, 1 failed** in 113.48s.
  - The sole failure is `test_registry_current_except_volatile_run_outputs`: the integration-owned `file_registry.json` lacks exactly the three new code/test paths. No functional test failed.
  - The shared registry was deliberately not overwritten under the concurrent-agent ownership rules. Integration should regenerate/sync it after reviewing this lane, then rerun the full suite.
- **Missing-secret CLI smoke:** returned exit **2**, `INCONCLUSIVE / SECRETS_ABSENT`, with zero orders and zero hedges.
- **Tracked DB hashes:** unchanged during all local audits.

## 6. Limitations and required human follow-up

- No authenticated exchange request was made from this sandbox. Remote fills and positions remain **unverified** until the owner runs the CLI in the approved demo Actions environment.
- A complete local/remote match is a point-in-time reconciliation, not a guarantee against a later trade. Repeat immediately before any owner-approved execution decision.
- Matching before/after user-data timestamps is a useful concurrency check, not a transactional snapshot guarantee; Kalshi describes the timestamp as approximate.
- Current portfolio endpoints have historical cutoffs. Missing archived order/fill evidence stays inconclusive; it is never converted to zero fills or a clean verdict.
- The demo account is shared. Unknown remote rows and net-quantity mismatches can represent another agent's activity; they are review findings, not proof of a defect and never authorization to cancel or hedge.
- This module does not yet wire itself into the emitting pipeline. That integration should happen only after owner review, with a complete reconciliation required before any new order and the existing rules-aware event guard retained.

## Recommended integration decision

**Merge this as an additive audit tool, not as permission to trade.** First resolve the local non-BET/side-flip findings through authenticated read-only reconciliation. Then have the order-path owner require a `COMPLETE` result and exact BET/signal correlation before re-enabling any emitting cycle. Keep all eight new sports research-only until the evidence, rules, official data, settlement, and calibration prerequisites above are independently verified.
