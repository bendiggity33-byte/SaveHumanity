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

## S31 — real demo fill fees: built, NOT yet run

- Module: `savehumanity/fills_fee_check__sh22b68fa5.py`. Only `GET /portfolio/fills` (paginated, cursor). A single `_get` choke point. It never calls an order endpoint. Output is sanitized (drops `subaccount_number`, balances).
- Tests: `tests/test_fills_fee_check__sh22b68fa5.py` (14 offline tests, including a fake-client test that every request is `GET`).
- Host: the client uses the **demo** REST base `https://external-api.demo.kalshi.co/trade-api/v2` (from `savehumanity/config.py`, as documented in `docs/08_kalshi_demo_api.md`). The docs example host `external-api-read.kalshi.com` is not a demo host and was NOT used.
- Workflow: `.github/workflows/fills-fee-check__sh22b68fa5.yml`. Secrets (`KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`) are passed only to the run step. Result commit carries `[skip ci]`.
- **Blocker found:** GitHub registers a workflow only from the default branch. After the push, the workflow did not appear in `gh workflow list` and `gh workflow run ... --ref <branch>` returned HTTP 404. The S31 run therefore **cannot start until the workflow file is on `main`** (after the PR merges, or a separate integration step). See F-S31-REG.
- The same run also resolves the reconciliation conflict (F-RESTING-1): the output includes `db_linkage`, which counts DB demo orders with and without fills.

## Verification performed this session

- Offline tests: `test_kalshi_fees__sh22b68fa5` (46 incl. 6 new), `test_fee_audit__sh22b68fa5` (14), `test_fills_fee_check__sh22b68fa5` (14): all pass.
- Mutation: ROUND_HALF_UP injected in memory → 2 PHILAL regression tests fail (as intended).
- CLI re-run: `research/arena-22b68fa5/FEE_PNL_AUDIT__sh22b68fa5.{md,json}` regenerated. Realized n=2, gross −0.5900, net taker −1.0532, 0 fee and 0 P&L mismatches on the 86 legacy paper rows.
- Reads only (no network, no credentials used): ledger, `savehumanity.db` (`mode=ro`), `data/auth_checks/*`, `data/reconcile_demo__sh6e70c39b.json`.
- No Kalshi or ESPN call from the sandbox (egress is GitHub, npm, PyPI only).

## Resume from here

(a) Once the workflow is on `main`: dispatch the S31 fills check (read-only). Compare `fee_cost` vs the official rule for every fill; check whether DB demo orders filled. (b) Ratify or reject S30 (`SETTLEMENT-FEE-AWARE-v2`) as a pre-registration before anything touches settlement. (c) Resolve the 8-vs-4 resting conflict with the S31 order-ID linkage. (d) Collapse duplicate settled paper rows (F-LEDGER-3) before any ROI is quoted.
