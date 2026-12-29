# Session log — arena/f69e0ab2-savehumanity (2026-12-29)

Directive: "Kalshi GitHub 4.0" — turn the ROI analysis into something simple to understand,
reproducible, and able to rank the best signals by ROI.

## Done this session

1. **Baseline.** Full pytest suite green before changes (`python -m pytest -q`).
2. **Repro check of the existing analysis.** `savehumanity.settlement_replay__sh5b82e809` with the
   frozen v2 spec refused to run against the live DB (`main DB sha256 != frozen`). With
   `--allow-different-db` it reproduces the committed v2 numbers exactly (51 settled, 120 seed-excluded,
   stored-BET +$2.13, top config +$4.81). Root cause of non-reproducibility: the tracked DB changes every cycle.
3. **Frozen spec first.** `strategies_prereg/SH-ROI-RANK-v1.json` (+ `.sha256`) written before any ranking table.
4. **Snapshot.** `data/roi_snapshot/roi_inputs.sqlite` (864 KB) + `MANIFEST.json`: signals (297),
   validation_gates (2970), simulations (88), games (90), markets (85, filtered to signal tickers),
   market_resolutions (27, filtered), finals (53). Integrity anchor = row-level content sha256
   `bc4b44c6…3222` (portable across SQLite builds).
5. **`savehumanity/roi_rank.py`.** `snapshot` / `verify` / `rank` subcommands. Reuses the replay's own
   resolver (S1 > S3 > S2), ladder (`stake_bet`, `summarize_bets`) and t-test, so numbers cannot drift.
   Adds: per-signal ROI, bootstrap 95% CI (seeded), drawdown, Brier, verdict rules, groupings by
   signal family, strategy, gate count, price band, BET vs REJECT, source, confidence tier.
6. **Outputs (deterministic, no wall-clock):** `reports/ROI_RANKING.md`, `data/roi_ranking.json|csv`,
   `data/roi_settled_signals.csv` (per-signal audit ledger).
7. **Reproduce:** `bash scripts/reproduce_roi.sh` (verify → rank → byte-compare). Tested offline.
8. **Tests:** `tests/test_roi_rank.py` — 26 tests: hand-computed ROI/drawdown, verdict rules, seeded
   bootstrap, classification, price bands, tamper detection, byte-for-byte reproduction, headline parity
   with the frozen v2 replay.
9. **Docs:** README top section, SUPREME_MASTER_RESEARCH_LINKS entry, this log.

## Findings (honest)

- Settled population is tiny and homogeneous: 51 signals, 14 games, one league (NBA moneyline),
  one strategy. All settled, 1 contract each: ROI −5.19%, CI [−30.7%, +20.8%], p = 0.59.
- Stored-BET ladder: 10 bets, +$2.13 on $23.70 (ROI +9.0%), p = 0.83. Not significant.
- BET vs REJECT: BET n=10 ROI +28.7% (CI spans 0); REJECT n=41 ROI −9.7% (CI spans 0). Directionally
  consistent with the gates adding value, but far too small to claim it. This is the first hypothesis to
  test out-of-sample.
- **No family or gate group is promotable.** Every ranked row either has n < 10 or a CI spanning 0.

## Deviations (logged in the report header too)

- One settled signal has a dead-book `market_prob = 0.0`. It is excluded from the market Brier score
  only (market Brier 0.2181 on n=50 vs 0.2138 on n=51 in the frozen v2 report). ROI and model_prob unaffected.
- The frozen v2 replay still refuses to run against the live DB without `--allow-different-db`; the
  supported reproduction path is now `roi_rank` on the snapshot.

## Not done this session (flagged, see FLAGGED FOR REVIEW)

- **No new market data was collected.** Sandbox egress allows only github.com, codeload.github.com,
  api.github.com, registry.npmjs.org, pypi.org and files.pythonhosted.org. Kalshi (demo or prod), ESPN,
  NBA, NWS and election/news sources are unreachable from here. Collection has to run in the GitHub
  Actions workflows, which already exist.
- **Kalshi demo was not contacted** and no demo orders were placed or evaluated this session.
- Weather, culture, elections, politics and mention categories: no new data this session. Existing
  weather code and the category audit remain the reference.
- GitHub Projects / Issues were not updated (no approved tool path from this sandbox).
- No new Actions workflow was added. The ROI check runs through the existing `tests.yml` pytest job.

## Next steps (highest priority first)

1. Re-snapshot after each Actions cycle (`python -m savehumanity.roi_rank snapshot`), commit the new
   `MANIFEST.json` and re-rank. Each snapshot is a new immutable point, so the history stays auditable.
2. Test the BET-vs-REJECT hypothesis forward, in the demo, with the spec frozen before those trades.
3. Widen the population: more settled NBA/NFL/NCAA games and non-sports tickers, so family-level ROI
   can reach n ≥ 10 for each family.
4. Add per-league and per-category groupings once non-moneyline settlements exist.
