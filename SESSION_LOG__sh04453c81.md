# Session log — arena/04453c81-savehumanity (2026-12-28)

- **Claim:** [#280](https://github.com/bendiggity33-byte/SaveHumanity/issues/280) (`status:in-progress`, `agent-claimed`)
- **Branch:** `arena/04453c81-savehumanity` · **Base:** `main@ad88931` · **PR:** [#288](https://github.com/bendiggity33-byte/SaveHumanity/pull/288) merged into `main` as `55df9d4` (`--merge`). `origin/main` is now `2d5548b`.
- **Status:** collection checkpointed on the branch; final analysis regenerated from run `52254528742`. **Ready for review, not promoted.** Result: 2 of 20 configurations are SUPPORTED under the frozen rule (both are S1 longshot fade, k=1 and k=2, which are the same trades). The post-hoc robustness check does not support treating that as a stable edge (see below).

## What this session found

1. **The canonical DB has no verified settled outcomes.** `settlements` and `market_resolutions` are empty and `trades` has 10 rows, so no gate configuration or strategy can be validated out of sample. This was the binding constraint for the directive's validation program.
2. **Live collection runs in GitHub Actions.** Earlier sessions recorded that sandbox egress blocks the Kalshi demo hosts and that the secrets are reachable only from Actions (see `LIMITATIONS_AND_FLAGGED_REVIEW.md` L23–L24). This session's data therefore all comes from workflow runs.
3. **Public settled-market data is available without credentials.** `GET /markets?status=settled` returns finalized markets with `result` (yes/no), `settlement_value_dollars` and `close_time`. Candlesticks: every v2 request reported endpoint `live` (3,295 requests); the `/historical/...` route was never needed in that run.
4. **The base rate is strongly NO.** Of 1,000,000 listed settled markets (listing capped), 835,641 resolved NO and 164,357 YES. Only 9.3% had any volume.
4b. **Final run (`52254528742`, 3,000 candle markets, stop `completed_targets`):** snapshot compacted to **93,370 traded rows, 0 zero-volume rows**. Primary universe n=3,212 (TRAIN 1,927 over 2026-12-18..27; TEST 1,285 over 2026-12-27..28). The compaction fix is verified on the committed data.
5. **The v1 sampler was wrong for the primary question.** Recent-first sampling was dominated by low-liquidity multivariate combo markets (`KXMVECROSSCATEGORY`, `KXMVEONEMISS`). Their books were one-sided at T-60m, so the primary universe was 604 markets, all from one day. This was diagnosed from the run and handled by a documented v2 addendum (see below), not by silently changing the code.
6. **Favorites look overpriced in the demo book.** In the 0.6–1.0 entry-mid bins, YES resolves less often than priced, and the flags fall outside the Wilson CI. H1 is now rejected in five bins on the larger universe (see the report, §2 and §6).
7. **S1 is SUPPORTED under the frozen rule at k=1 and k=2 (n_test 391, Bonferroni lower bound +0.0071), but it is not promoted.** Post-hoc diagnostics (`reports/SETTLED_ROBUSTNESS__sh04453c81.md`, not part of the verdict):
   - **TRAIN mean net is negative** (−0.039/contract, n=465). The frozen rule checks TEST only, so it does not catch this. Its sign flips between early and late December.
   - **TEST covers two calendar days** (2026-12-27 and 2026-12-28). The "both halves positive" check is therefore one day against another. A day-clustered interval cannot be estimated.
   - **99.7% of TEST trades are Sports**, and all 13 TEST losses are Sports.
   - The k=2 and k=4 rows duplicate k=1 and k=3 because G2 and G4 are already enforced by the universe filter. The gate-count sweep has three distinct configurations, not five.
   - The break-even fee (+0.035/contract) is below typical exchange fees. Fees are unverified here (S29), so the edge may not survive them.
   - Decision: the S1 label is recorded as frozen, flagged FRAGILE, and not promoted. No demo orders were placed; this session is research only.

## Pre-registration trail (auditable)

| Commit | What |
|---|---|
| `d4adb80` | v1 spec frozen at 06:59:26Z (`strategies_prereg/PREREG_sh04453c81_settled_gate_sweep.json`). **Disclosure:** before this freeze I read the Kalshi docs and fetched a three-market demo listing (`status=settled&limit=3`) to learn the field shapes. No outcome-level analysis was run before the freeze |
| run `52245687336` | v1 collection and analysis. Archived unchanged: `reports/archive/SETTLED_GATE_SWEEP__sh04453c81__v1_run52245687336.md` and `data/settled_history/archive_analysis_v1__sh04453c81_run52245687336.json` |
| `4822726` | **v2 addendum frozen before the v2 pull** (`…_v2_sampler_addendum.json`): volume-first sampling, listing caps 1,000 pages, traded-only snapshot with aggregate counts, sampler tag per row. Strategies, gates, split and verdict rule unchanged |
| `e24bdea` | v2 implementation (47 tests) |
| `3d34361` | descriptive base rates of traded settled markets (category and series, Wilson CI) |
| `d6c341a` | fix: compaction also drops untraded rows already in the snapshot (regression test) |
| `cbc4391` | hypothesis status computed from the tests (H1–H5); report limitations corrected |

## Verification performed

- Offline: focused suites (history, analysis, robustness) pass, and the full offline suite passes (2,098 registry entries). Covers the path guard (orders, portfolio and production hosts refused), pagination and truncation, the entry rule, candle-route fallback, checkpoint resume, a **null market that must not be SUPPORTED**, and a **planted edge that must be detected**.
- Live: the Actions workflow `settled-history__sh04453c81.yml` ran on the branch.
  - `52245687336` (v1) and `52248914346` (v2): success.
  - `52249117468`: ran on **`3d34361`, not `d6c341a`** (pre-fix checkout). Its collect, analysis and commit steps succeeded and no data commit from it reached the branch. Its job summary step failed (cosmetic). It does **not** test the compaction fix.
  - `52254389276`: cancelled by the concurrency group (superseded).
  - `52254528742`: success on `cbc4391` (includes the fix). This is the run whose outputs are committed (`ce9901a`). Each run's provenance (page SHA-256, counts, endpoint use, stop reason) is in `data/settled_history/run_log__sh04453c81.jsonl`.
- Registry: `file_registry.json` was updated surgically (only this session's files upserted), not regenerated for the whole tree.

## Files (this session)

- Code: `savehumanity/settled_history__sh04453c81.py` (collector), `savehumanity/settled_analysis__sh04453c81.py` (analysis), `savehumanity/settled_robustness__sh04453c81.py` (post-hoc diagnostics, not part of the verdict)
- Tests: `tests/test_settled_history__sh04453c81.py`, `tests/test_settled_analysis__sh04453c81.py`, `tests/test_settled_robustness__sh04453c81.py`
- Workflow: `.github/workflows/settled-history__sh04453c81.yml`
- Pre-registration: `strategies_prereg/PREREG_sh04453c81_settled_gate_sweep.json`, `…_v2_sampler_addendum.json`
- Data (durable, gzip where large): `data/settled_history/{settled_markets,entries}__sh04453c81.jsonl.gz`, `run_log__sh04453c81.jsonl`, `analysis__sh04453c81.json`, `archive_analysis_v1__…json`
- Report: `reports/SETTLED_GATE_SWEEP__sh04453c81.md` (auto-generated), robustness `reports/SETTLED_ROBUSTNESS__sh04453c81.md` and `data/settled_history/posthoc_robustness__sh04453c81.json`, archive `reports/archive/…v1…md`

## Limitations I am carrying forward

See `LIMITATIONS_AND_FLAGGED_REVIEW.md`, section "Session arena/04453c81". Main points: DEMO venue only, gross of fees, high-volume selection bias in v2, listing caps still truncate the 1M+ settled listing, and unbounded per-trade ROI for cheap contracts (read net per contract alongside it).

## Next steps (for the next session)

1. The universe is now 3,212, but TEST spans only two calendar days. More collection adds more of the same window. The next useful step is a fresh, later window (markets settled after 2026-12-28) that the frozen S1 rule can be tested on, without re-tuning.
2. Fix the listing cap properly (cursor pagination beyond 1M, or a `min_close_ts` window) so the universe is complete, not truncated.
3. Pre-register a v3 with a fee model only after the Kalshi fee schedule is verified from official docs. Until then, use the break-even fee.
4. Compare S1 against a **fresh** out-of-sample window (new settled markets collected after the v2 cut-off) before any claim. Do not re-tune on TEST.
