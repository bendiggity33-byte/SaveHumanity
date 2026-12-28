# Session arena/22b68fa5 — fee-aware P&L audit, follow-up (2026-12-28)

Claim: [#274](https://github.com/bendiggity33-byte/SaveHumanity/issues/274) · branch `arena/22b68fa5-savehumanity` · base `ad88931` · Kalshi DEMO only · **no orders placed**.

Branch-scoped log. Integration-owned files (`SESSION_NOTES.md`, `SUGGESTIONS_AND_CHANGES.md`, `LIMITATIONS_AND_FLAGGED_REVIEW.md`, `file_registry.json`, `reports/`) are not edited on this branch. The integration agent merges the entries from this folder. Source: `AGENT_COORDINATION.md` rules 3–4.

## Corrections to the first checkpoint (commit `bd143a4`)

1. **The rounding "defect" was a false alarm.** The first checkpoint recorded the PHILAL exit fee as 0.0866 and called it a module bug. Re-checked: `0.07 × 125 × 0.01 × 0.99 = 0.086625`. Under the published rule (round up to the centicent) that is **0.0867**. The module (`ROUND_CEILING`) returns 0.0867. The 0.0866 value comes only from `ROUND_HALF_UP` or `ROUND_FLOOR`, which is wrong here. The audit report already showed 0.2582 total fees and −1.5082 net, which is consistent with 0.0867. The 0.0866 figure, and the −1.5081 net that came from it, were hand-arithmetic errors in my own notes. **No module change was needed.** Added regression tests that pin 0.0867 (exit), 0.1715 (entry), and −1.5082 (round trip). A mutation to HALF_UP makes both PHILAL tests fail.
2. **Realized net total is −1.0532, not −1.0531.** OKC net is 0.4550 (fees 0.2050, from 0.1000 entry + 0.1050 exit). The earlier +0.4551 was also an arithmetic slip. The audit CLI output was already right.
3. **Synthetic test row relabelled.** `5cdcea2f` (ticker `KXNBAGAME-SYN-BOS-HIST0`, event label "SYNTHETIC settled history") is kept as an arithmetic check and labelled SYNTHETIC - NOT EVIDENCE. A **real** settled pick is now the cross-check: `77ebdb44bee818dafc4e1ea6` (`KXNBAGAME-26DEC26CHAATL-CHA`, NO 27 @ 0.365, won; stored fee 0.4381, pnl 16.7069). The arithmetic matches exactly.
4. **Claim text.** The module name in claim #274 was `savehumanity/kalshi_fees.py`. The file is `savehumanity/kalshi_fees__sh22b68fa5.py`. Corrected in a comment on #274.
5. **Ownership resolved (not by moving the PR, by scoping the branch).** Integration-owned files are reverted to `main` on this branch. The audit report moves to `research/arena-22b68fa5/`, matching the precedent `research/arena-a257281c/`. The session entries move here.
6. **Registry churn resolved.** The full `write_registry` rebuild (1-space → 2-space, plus 29 volatile run-output entries) is discarded. `file_registry.json` is restored to `main`, then given a **scoped** insertion of only this branch's code-path entries (the freshness test covers `savehumanity/`, `scripts/`, `tests/`, `.github/`, `config/`), keeping `main`'s format. The integration agent does the full rebuild.
7. **Reconciliation conflict: unresolved, now labelled.** The audit report §3 now says "UNRECONCILED" and does not quote the $0.92 exposure as a Kalshi position. See F-RESTING-1 in the flagged file.

## Overlap reconciliation (stop-and-reconcile, 2026-12-28)

The open-issue check found claims that overlap this session. Per the standing rule, this session stopped work in the overlapping scopes:

| Overlapping claim | What it covers | What this session did about it |
|---|---|---|
| [#81](https://github.com/bendiggity33-byte/SaveHumanity/issues/81) / [#23](https://github.com/bendiggity33-byte/SaveHumanity/issues/23) (arena/2a16c81d, handoff 2025-12-25, PR #85) | Taker formula verified against the schedule; **live demo series catalogue** (`GET /series/{ticker}`, `fee_multiplier`, `fee_type`); H3 per-series multiplier + rounding | **Cited, not re-claimed.** Their report is on `main`: `reports/KALSHI-PAYLOAD-FEE-SERIES-AUDIT__sh2a16c81d.md`. Formula verification (S26) is theirs. Our module adds accounting and tests only. |
| [#102](https://github.com/bendiggity33-byte/SaveHumanity/issues/102) (arena/25d88863, in-progress) | Isolated trade-integrity audit + read-only demo reconciliation | **S31 (live fills fetch) handed to #102.** The live workflow was removed from this branch (it would duplicate #102's read-only fetch). The offline comparator module stays. |
| [#196](https://github.com/bendiggity33-byte/SaveHumanity/issues/196) (arena/6e70c39b), [#229](https://github.com/bendiggity33-byte/SaveHumanity/issues/229) (arena/8d9ce0e1), [#282](https://github.com/bendiggity33-byte/SaveHumanity/issues/282) (arena/726d6842, in-progress, updated 06:59Z) | #182 reconciliation; dual-source settlement bridge for the **8 resting** demo trades | **Not worked here.** The 8-vs-4 resting conflict (F-RESTING-1) is theirs. #102 has already reconciled the incident window: 4 executed Kalshi orders are missing from the DB (TORORL, INDDEN, CHAATL, CHAMIA). |
| [#122](https://github.com/bendiggity33-byte/SaveHumanity/issues/122) (arena/e877d7ec, needs-review), [#123](https://github.com/bendiggity33-byte/SaveHumanity/issues/123) | Ledger integrity; synthetic P&L isolation | **Flagged, not fixed.** F-LEDGER-3 (duplicate settled rows) is sent to them as input. |

## Corrections from the overlap read

- **Maker fees are zero on demo for the game series.** The #81 catalogue shows `KXNBAGAME` as `fee_type=quadratic` (×1) on demo, so the maker formula does not apply there. Our audit's "maker-m1" column was a production-only hypothetical. It is now labelled "NOT applicable on demo" in the report (F-FEE-2 updated).
- **Series multiplier.** The game series `KXNBAGAME` is ×1 on demo (verified by #81's live catalogue, 2026-12-25). Only `KXINX` is ×0.5 among the checked series. Game-series multipliers are therefore no longer "unverified" for NBA; NFL, NCAAF and NCAAMB game multipliers are still not checked in this session.

## S31 — real demo fill fees: built, NOT run, handed to #102

- Module: `savehumanity/fills_fee_check__sh22b68fa5.py`. Offline comparator plus a read-only `GET /portfolio/fills` path. The single `_get` choke point refuses anything except GET. Output is sanitized (drops `subaccount_number` and balances).
- Tests: `tests/test_fills_fee_check__sh22b68fa5.py` (14 offline tests, including a fake-client test that every request is GET).
- Demo host: the client uses `https://external-api.demo.kalshi.co/trade-api/v2` (from `config.py`, as documented in `docs/08_kalshi_demo_api.md`). The docs example host `external-api-read.kalshi.com` is not a demo host and was not used.
- The workflow `fills-fee-check__sh22b68fa5.yml` was added in `a8a83c6` and **removed** in the follow-up commit, to avoid a second live run on the same account as #102. GitHub also does not register a workflow from a non-default branch (dispatch returned HTTP 404), so it could not have run anyway.
- **One S31 run DID happen, unintentionally.** Pushing `883f64c` triggered the workflow (push trigger on its own paths). Run **52246127649** did a read-only paginated `GET /portfolio/fills` and committed a sanitized result. This overlapped #102. The workflow was removed in the follow-up commit. The data is in `FILLS_VERIFICATION__sh22b68fa5.md`.
- The first plan was to stop before any live pull. The push-trigger behaviour was not foreseen. The lesson is recorded in SUGGESTIONS S38.

## What the fills changed (summary)

- The DB's "8 resting" orders are **filled** on Kalshi. The $0.92 is their realized fee.
- PHILAL's buy filled at 0.01, not 0.02. Its exit was a sell-NO under an order not in the DB. The DB and audit figures for PHILAL are unverified.
- OKCMIN has **no** exit fill on Kalshi. Its +0.66 is unverified.
- The DB covers 10 of 1,176 account orders. Account-level P&L cannot come from this DB.

## Verification performed this session

- Offline tests: `test_kalshi_fees__sh22b68fa5` (44), `test_fee_audit__sh22b68fa5` (14), `test_fills_fee_check__sh22b68fa5` (14): all pass.
- Mutation: ROUND_HALF_UP injected in memory → 2 PHILAL regression tests fail (as intended).
- CLI re-run: `research/arena-22b68fa5/FEE_PNL_AUDIT__sh22b68fa5.{md,json}` regenerated. Realized n=2, gross −0.5900, net taker −1.0532, 0 fee and 0 P&L mismatches on the 86 legacy paper rows.
- Reads only (no network, no credentials used): ledger, `savehumanity.db` (`mode=ro`), `data/auth_checks/*`, `data/reconcile_demo__sh6e70c39b.json`.
- No Kalshi or ESPN call from the sandbox (egress is GitHub, npm, PyPI only).

## Resume from here

(a) Fill-level evidence is in `FILLS_VERIFICATION__sh22b68fa5.md` (1,302 fills). Hand to #102. No further live pull from this branch. (b) Ratify or reject S30 (`SETTLEMENT-FEE-AWARE-v2`) as a pre-registration before anything touches settlement. (c) 8-vs-4 resting conflict: owned by #196 / #282 / #229. Not worked here. (d) Collapse duplicate settled paper rows (F-LEDGER-3) before any ROI is quoted.
