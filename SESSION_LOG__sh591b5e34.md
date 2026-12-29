# Session log — arena/591b5e34-savehumanity (sh591b5e34), 2026-12-29

Branch: `arena/591b5e34-savehumanity` (from `8d8f4d2` on main). Demo-only throughout;
this session made **no trades and no network calls** — it is a read-only analysis
consolidation. Directive applied autonomously: turn the ROI analysis into something
simple to understand, reproducible, and ranked by ROI.

## Problem found at baseline (verified by reading the code/reports and the DB)

ROI existed as three different numbers in three different places, easy to confuse:

1. `reports/STRATEGY_LEADERBOARD.md` (`savehumanity/leaderboard.py`, 2026-12-28):
   demo-book only, **1 strategy, 2 settled trades** (-12.2%) — and stale the moment the
   DB grew (24 trades at session start).
2. `reports/STRATEGY_LEADERBOARD__sh4b843912.md` (`gate_tournament.py`): **model-implied**
   ROI of 432 counterfactual gate configs (top config +107.6% — a hypothesis at frozen
   model probabilities, settled_n=0 at generation time).
3. `reports/SETTLEMENT_REPLAY__sh5b82e809.md` (frozen 144-config realized grid):
   stored-BET ladder **+$2.13 on $23.70 (+9.0%, p=0.83, not significant)** over
   51 settled signals = **14 games**; the top-20 table is 20 near-identical configs.

None of them ranked *signals*, and none offered a one-command reproduce/verify path.

## What was built

`savehumanity/roi_ranking.py` (`roi_ranking-v1-sh591b5e34`) — one deterministic,
offline, read-only command:

```bash
python -m savehumanity.roi_ranking            # regenerate everything from data/savehumanity.db
python -m savehumanity.roi_ranking --check    # verify committed JSON reproduces (exit 0/1)
```

Design decisions (autonomous, documented here and in the module docstring):

- **One ROI formula everywhere:** `net after fees / cost staked`, fee
  `0.07 * price * (1-price)` per contract (the frozen replay's ASSUMED convention,
  labelled as such). Losses can be slightly beyond -100% because the fee is in the
  numerator while stake = price paid.
- **Three flavours, never blended:** (1) recorded demo-trade ROI, (2) settled-signal
  ROI at **1 contract each** (the main ranking — equal contracts make signals
  comparable), (3) model-implied ROI stays in the gate-tournament report and is only
  pointed to. A ladder-staked stored-BET cross-check ties flavour (2) to the frozen
  replay's weighting.
- **Settlement/gate loading reused verbatim** from the frozen code paths
  (`gate_tournament.load_signals`; `settlement_replay__sh5b82e809.resolve_signal`
  v2 multi-source S1>S3>S2, seed-excluded, lookahead-excluded) so numbers cannot
  silently drift from prior reports. DB opened `mode=ro`.
- **Ranking:** every settled signal ranked by net/contract (CSV/JSON full list);
  group tables by decision, gates passed, entry price, stored EV, model prob,
  estimator disagreement, strategy, category, side. Groups carry **two ranks**:
  pure ROI order, and an evidence-first order (RANKED > WATCH > PROVISIONAL, then ROI).
- **Effective sample = distinct games.** RANKED requires >=30 distinct settled games
  and >=30 signals (matching the project's existing 30-trade / 30-game evidence bars);
  WATCH >=10 games. At 14 games nothing is RANKED — every table says so.
- **Reproducibility:** pure `compute_ranking()` has no clock/paths; `run()` adds
  provenance (generated_at, git commit, DB SHA-256). Settled-signal-set and trade-set
  SHA-256s are recorded in the payload/report. `--check` recomputes and compares,
  ignoring only the volatile provenance fields.

Outputs: `reports/ROI_RANKING.md` (the simple page), `reports/roi_ranking.json`,
`data/roi_ranking_signals.csv` (51 ranked signals), `docs/roi_ranking.html`
(standalone static page, publishable via the existing Pages workflow).

## Verified results on the canonical DB at session start (297 signals, 24 trades)

Coverage: 297 stored signals -> **51 settled** (120 seed-excluded, 126 unresolved),
**14 distinct games, 27 tickers**, all S1 Kalshi resolutions, all NBA / yes /
`SH-STRAT-005-...-v1` (no cross-category or cross-strategy ranking is possible yet).

Headline (all PROVISIONAL at 14 games):

- All settled signals, 1 contract each: **-5.2%** (-$1.33 on $25.55, win 49.0%).
  First-signal-per-ticker dedup: -5.5% (n=27) — repeated emissions don't drive it.
- Stored **BET** signals: **+28.7%** 1-contract (+$0.86 on $3.00, n=10);
  REJECT-marked: -9.7%. Ladder-staked BET: **+9.0%** (+$2.13 on $23.70).
- By gates passed (1-ct): 9/10 +75.0% (n=6), 8/10 +21.1% (n=12), 6/10 +7.1% (n=10),
  7/10 -29.5% (n=22), 10/10 -104.1% (n=1). Non-monotonic at the top — noise, stated as such.
- By model prob: <40% won **0/11** (-104.5%); >=60% won 6/6 (+46.6%, 3 games). Flagged
  as a hypothesis for out-of-sample testing, not a rule change.
- Recorded demo exits: **-12.2%** (-$0.59, 2 closed trades). Hold-to-settlement on the
  9 resolved trades: **+22.1%** (+$4.70 on $21.24) — the exit rules gave back the gap
  on the two closed trades (-$1.25 vs -$2.67 hold; +$0.66 vs +$3.56 hold).

**Independent cross-check (run this session):** `settlement_replay.run_replay`
(v2 sources, `--allow-different-db`) on the same DB agrees exactly — stored-BET
n=10 net $2.13 cost $23.70, per-contract n=51 net -$1.33, identical counts, and
0/24 per-trade hold-to-settlement mismatches. `--check`: **MATCH**
(settled-signal-set SHA-256 `00a5824b…`).

## Tests

`tests/test_roi_ranking__sh591b5e34.py` — 8 tests, all passing, expectations
hand-computed from the documented formula on a synthetic in-memory DB (score math,
bucket boundaries, distinct-game status tiers, pure-vs-evidence-first ranks,
full tiny-DB compute incl. seed/unresolved counts and recorded-vs-hold trades,
fee override, determinism + tamper detection in the match logic, HTML escaping).
Neighbouring suites (leaderboard, settlement replay, gate tournament) also pass.
Existing CI (`pytest tests/`) picks the new tests up automatically; no new workflow
was added (repo already carries ~80 — see SUGGESTIONS S-591b3 for wiring regeneration
into the canonical v4 cycle commit-back instead).

## Limitations / flagged for review

- **14 games is not evidence.** No group is RANKED; every ROI above is provisional.
  The binding constraint remains settlement count (open item T-591b4), not ranking method.
- Fee rate 0.07 is the project's ASSUMED frozen convention, not a verified Kalshi
  fee schedule — `--fee-rate` exists and is recorded in the payload when overridden.
- `price_usd` is scored as the held-side entry price per the frozen replay convention;
  all 51 settled signals are YES-side NBA moneylines, so no NO-side pricing question
  arises in the current settled set. Revisit if NO-side/volume categories settle.
- Category is derived from the series ticker (`config.categorize_series`), not a stored
  signal column; today that yields a single "NBA" group.
- `reports/roi_ranking.json` will go stale when the live cycle next updates the DB
  until regenerated (S-591b3). `--check` failing after a DB update means "regenerate",
  by design.

## Checkpoint / how to resume

1. `python -m savehumanity.roi_ranking --check` — expect MATCH on this branch's DB.
2. After any live cycle that ingests resolutions: `python -m savehumanity.roi_ranking`
   and commit the four outputs. Watch `settled_distinct_games` toward 30.
3. Next research step (not taken here, deliberately): preregister the model<40%
   and >=60% observations as out-of-sample hypotheses before the next 30 games settle;
   do not tune gates on the 14-game sample this page describes.
