# Session log — arena/d9bb90e2-savehumanity ("Kalshi github 4.0")

Date: 2026-12-29 · Branch: `arena/d9bb90e2-savehumanity` (base `8d8f4d2` on main)

## Ask

> Turn our ROI analysis into something simple to understand, with a way to
> reproduce the results, ranking the best signals by ROI.

## Diagnosis (why the old ROI views confused)

Three existing views answered three different questions and read like one ranking:

1. `leaderboard.py` / STRATEGY_LEADERBOARD.md — actual demo trades (recorded
   exits). Correct, but n=2 settled.
2. `settlement_replay__sh5b82e809.py` — hold-to-settlement replay + 144-config
   grid on 51 raw settled signals. Raw count double-counts: 24 of the 51 are
   re-emissions of the same leg, and both legs of 14 games count as separate
   bets (near-mirror outcomes).
3. `reports.py` / RANKINGS.md — signals ranked by *claimed* (model-implied)
   EV. That ranks model confidence (seed rows dominate the top), not profit.

## Delivered

- **`savehumanity/roi_ranking.py`** — single canonical ROI ranking:
  - Frozen settlement resolver reused as-is (S1 Kalshi resolution > S3 main-DB
    final > S2 ESPN final; seed excluded; lookahead excluded).
  - 1 contract per signal at stored price, assumed fee `0.07·p·(1−p)` (same
    formula as settlement replay; gross shown alongside net).
  - **Dedup**: first signal per (ticker, side, strategy) — earliest ts, tie
    lowest id (`roi-dedup-v1`). Duplicates reported, never counted twice.
  - Groups ranked by ROI (strategy, decision, league) and natural-order
    bucket tables (gates passed, price, claimed edge, model prob) with
    win-rate Wilson 95% CIs, t/p on per-signal ROI, max drawdown, time-half
    stability. RANKED tier needs ≥30 deduped signals across ≥15 distinct
    games; lucky small groups sort below RANKED groups.
  - Small gate-count sweep (k=5..10, gid-only axis `prov+risk` hard) with
    Bonferroni over 6 — deliberately not a second 144-config search.
  - Demo book reused verbatim from `leaderboard` metrics; never blended.
  - Reproducibility: inputs SHA-256 (signals+gates, resolutions, games,
    demo trades, finals-DB hash, fee, dedup rule) + payload SHA-256
    (excludes timestamp/command). `--verify` recomputes and also re-hashes
    the committed JSON content (tamper-evident), exit 0/1.
- **Outputs** (regenerated, committed): `reports/ROI_RANKING.md`,
  `reports/roi_ranking.json`, `reports/roi_signals.csv`.
- **`tests/test_roi_ranking.py`** — 13 tests: hand-computed economics,
  dedup, confidence tiers, Wilson CI, ranking order, buckets, sweep,
  hash stability across timestamps, empty case, real-DB CLI + `--verify`
  tamper test.
- **README.md** — "ROI ranking — start here" pointer after the demo-only note.

## Headline numbers on the committed DB (2026-12-29, verify-key f021dca0…)

- Funnel: 297 signals → 120 seed-excluded → 51 settled raw → **27 deduped**
  (24 duplicates removed) from **14 games / 27 tickers**. Settled share of
  non-seed signals: 28.8% (126 unresolved) — ROI describes the settled subset only.
- All deduped (1c each): net −$0.73 on $13.32 → **ROI −5.5% net** (−2.4%
  gross), win rate 48.1%, t=−0.46, p=0.65 → **PROVISIONAL, not proven**.
- Stored BET deduped: +49.7% (n=9, MICRO, p=0.66). Stored REJECT had-they-been-bet:
  −18.8% (n=18, p=0.18). Direction favors the gates; neither is significant.
- Gate sweep k5..k8 admit the *identical* deduped set (9 bets, = stored BET
  set): the provenance+risk hard gates bind before the count does. k9: n=6,
  +75.0%, p=0.64, both-halves positive but tiny. k10: 0 deduped (1 raw duplicate).
- Actual demo book (separate): 2 settled/closed, net −$0.59 on $4.84, ROI
  −12.2%, PROVISIONAL; 22 resting/executed are exposure.
- **No group is RANKED.** Every ROI above is a hint, not a promotion decision.
  Independently recomputed outside the new module (net/cost for ALL/BET/REJECT
  deduped sets) — exact agreement.

## Reproduce / verify

```bash
python -m savehumanity.roi_ranking
python -m savehumanity.roi_ranking --verify
python -m pytest tests/test_roi_ranking.py tests/test_leaderboard__sh_e2ac4cdc.py tests/test_settlement_replay__sh5b82e809.py -q
```

## Limitations / flagged

- Settled n is 14 games: calibration/bucket patterns (e.g. model 0.30–0.40
  bucket 0/5) are game-level noise until more distinct games settle.
- Fees remain ASSUMED (0.07·p·(1−p)), not fill-receipt fees — gross ROI is
  shown alongside net everywhere.
- `side=no` signals would be scored with `price_usd` as held-side price
  (settlement-replay convention); none exist in current signals (all `yes`),
  and the report warns if that changes.
- Unresolved share is high (71% of non-seed): settled-subset selection bias
  is possible and is printed in the report, not buried.

## Next checkpoint

Re-run after the next settlement ingest; promotion decisions wait for
≥30 deduped settled signals across ≥15 games (RANKED tier). If `bet` vs
`reject` gap persists at larger n, the gate bar is earning its keep;
if it vanishes, revisit gate thresholds via the settlement-replay grid.
