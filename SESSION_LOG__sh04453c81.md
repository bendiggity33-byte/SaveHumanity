# Session log — arena/04453c81-savehumanity (2026-12-28)

- **Claim:** [#280](https://github.com/bendiggity33-byte/SaveHumanity/issues/280) (`status:in-progress`, `agent-claimed`)
- **Branch:** `arena/04453c81-savehumanity` · **Base:** `main@ad88931` · **PR:** [#288](https://github.com/bendiggity33-byte/SaveHumanity/pull/288) merged into `main` as `55df9d4` (`--merge`). `origin/main` is now `2d5548b`.
- **Status:** collection checkpointed on the branch; analysis regenerated per run. Needs-review once the last run lands.

## What this session found

1. **The canonical DB has no verified settled outcomes.** `settlements` and `market_resolutions` are empty and `trades` has 10 rows, so no gate configuration or strategy can be validated out of sample. This was the binding constraint for the directive's validation program.
2. **Live collection runs in GitHub Actions.** Earlier sessions recorded that sandbox egress blocks the Kalshi demo hosts and that the secrets are reachable only from Actions (see `LIMITATIONS_AND_FLAGGED_REVIEW.md` L23–L24). This session's data therefore all comes from workflow runs.
3. **Public settled-market data is available without credentials.** `GET /markets?status=settled` returns finalized markets with `result` (yes/no), `settlement_value_dollars` and `close_time`. Candlesticks: every v2 request reported endpoint `live` (3,295 requests); the `/historical/...` route was never needed in that run.
4. **The base rate is strongly NO.** Of 1,000,000 listed settled markets (listing capped), 835,641 resolved NO and 164,357 YES. Only 9.3% had any volume.
5. **The v1 sampler was wrong for the primary question.** Recent-first sampling was dominated by low-liquidity multivariate combo markets (`KXMVECROSSCATEGORY`, `KXMVEONEMISS`). Their books were one-sided at T-60m, so the primary universe was 604 markets, all from one day. This was diagnosed from the run and handled by a documented v2 addendum (see below), not by silently changing the code.
6. **Favorites look overpriced in the demo book.** In the 0.6–1.0 entry-mid bins, YES resolves less often than priced, and the flags fall outside the Wilson CI (see the report, §2 and §6).
7. **One candidate, not promoted.** S1 (buy NO when YES mid is in [0.03, 0.15]) has a positive mean return in both halves of TEST, and it rises with gate count (TEST mean +0.017 at k=0 to +0.047 at k=4). It is underpowered (n_test 105–181 < 200). The Bonferroni-adjusted lower bound is negative for every k. Verdict: **NOT SUPPORTED** under the frozen rule.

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

- Offline: 49 tests pass on the current head (`tests/test_settled_history__sh04453c81.py`, `tests/test_settled_analysis__sh04453c81.py`). Covers the path guard (orders, portfolio and production hosts refused), pagination and truncation, the entry rule, candle-route fallback, checkpoint resume, a **null market that must not be SUPPORTED**, and a **planted edge that must be detected**.
- Live: the Actions workflow `settled-history__sh04453c81.yml` ran on the branch (runs `52245687336` and `52248914346` completed; `52249117468` in progress at last check; `52254389276` cancelled by the concurrency group; `52254528742` pending). Each run's provenance (page SHA-256, counts, endpoint use, stop reason) is in `data/settled_history/run_log__sh04453c81.jsonl`.
- Registry: `file_registry.json` was updated surgically (only this session's files upserted), not regenerated for the whole tree.

## Files (this session)

- Code: `savehumanity/settled_history__sh04453c81.py` (collector), `savehumanity/settled_analysis__sh04453c81.py` (analysis)
- Tests: `tests/test_settled_history__sh04453c81.py`, `tests/test_settled_analysis__sh04453c81.py`
- Workflow: `.github/workflows/settled-history__sh04453c81.yml`
- Pre-registration: `strategies_prereg/PREREG_sh04453c81_settled_gate_sweep.json`, `…_v2_sampler_addendum.json`
- Data (durable, gzip where large): `data/settled_history/{settled_markets,entries}__sh04453c81.jsonl.gz`, `run_log__sh04453c81.jsonl`, `analysis__sh04453c81.json`, `archive_analysis_v1__…json`
- Report: `reports/SETTLED_GATE_SWEEP__sh04453c81.md` (auto-generated), archive `reports/archive/…v1…md`

## Limitations I am carrying forward

See `LIMITATIONS_AND_FLAGGED_REVIEW.md`, section "Session arena/04453c81". Main points: DEMO venue only, gross of fees, high-volume selection bias in v2, listing caps still truncate the 1M+ settled listing, and unbounded per-trade ROI for cheap contracts (read net per contract alongside it).

## Next steps (for the next session)

1. Keep running the checkpointed collector (`max_candle_markets` 3000–4000 per run) until the volume-ordered candidate pool is exhausted or the primary universe reaches about 3,000, then re-run the analysis. That is the point where TEST can reach n ≥ 200 for more than one configuration.
2. Fix the listing cap properly (cursor pagination beyond 1M, or a `min_close_ts` window) so the universe is complete, not truncated.
3. Pre-register a v3 with a fee model only after the Kalshi fee schedule is verified from official docs. Until then, use the break-even fee.
4. Compare S1 against a **fresh** out-of-sample window (new settled markets collected after the v2 cut-off) before any claim. Do not re-tune on TEST.
