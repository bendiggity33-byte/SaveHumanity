# SESSION LOG — dcedf805 (branch `arena/dcedf805-savehumanity`, base `5b5a086`)

**Directive ("Kalshi github 4.0"):** turn the ROI analysis into something simple to read,
reproducible, with the best signals ranked by ROI, and easy tables at the top of the repo.
The directive also lists a much larger autonomous program (new data collection in every
sport and category, demo trading, validation-gate sweeps). This session deliberately scoped
to the ROI front door and its reproducibility. The rest is recorded as open work in §6.

## 1. State found at the start

| Finding | Evidence | Consequence |
|---|---|---|
| Five overlapping ROI reports and modules with different fee and cost conventions (`roi_rank`, `roi_rank__sh6cae3694`, `signal_roi`, `settlement_replay`, `gate_tournament`). The same signal showed +228.4% in one report and +239.9% in another. | `reports/ROI_BOTTOM_LINE.md` vs `reports/ROI_ANALYSIS.md` | Nobody could tell which number to trust. |
| `reports/ROI_RANKING.md` was linked from the README but **did not exist** on this branch. | `ls reports/` | Broken front-door link. |
| The committed ROI snapshot was **stale**: 297 rows / 51 settled (2026-12-29T06:09Z), while the live DB had 351 / 63. | `data/roi_dataset/snapshot_manifest.json` | The published ranking was not the current data. |
| `roi_rank__sh6cae3694 --check` **fails** on the untouched base commit. It hashes the *live* DB, which a collector rewrites every cycle, so it can never pass for long. | `tests/test_roi_rank__sh6cae3694.py` fails at `5b5a086` too (verified with `git archive`) | Pre-existing, not caused by this session. Flagged (§5). |
| `file_registry.json` was already stale (dashboard hash) and did not cover the workflow file I edited. | `tests/h9c4e2a7b803__test_data_integrity.py` | Regenerated with the repo's own `savehumanity.ids.write_registry`. |

## 2. What was built (all from one frozen input)

1. **Frozen snapshot refreshed** — `data/roi_dataset/signals_snapshot.csv`, 351 rows, sha256
   `c0f4c1a1…e8`, exported read-only from `data/savehumanity.db`
   (sha256 `66341689…6d96`, git `5b5a086`). Re-export is byte-identical (checked).
   The old snapshot is archived at `data/roi_dataset/history/snapshot_2026-12-29T06-09Z_297rows/`.
2. **`reports/ROI_RANKING.md`** regenerated from that snapshot (fixes the broken link).
3. **`savehumanity/roi_board.py`** — presentation layer over the existing `roi_rank` engine. It
   reads only the snapshot (never opens SQLite, tested), refuses a snapshot whose hash does not
   match its manifest, and writes:
   - `reports/ROI_LEADERBOARD.md` — bottom line, headline, strategies, gate counts, ranked
     groups, every settled signal ranked by ROI, one row per market, fee sensitivity,
     reproduce steps, limits.
   - the marked **START HERE** block at the top of `README.md`.
   - `--check` exits 1 if either file is stale. Rebuilds are byte-identical.
4. **`tests/test_roi_board.py`** — 31 tests (parametrised): hand-computed PnL and ROI, verdict thresholds,
   ROI-first ordering, leave-one-out, fee models, an independent recomputation of the headline
   from raw CSV, tamper detection, a stale-README failure case, and a "never opens the DB" test.
5. **`scripts/reproduce_roi_board.sh`** — one command: check snapshot → board check → ranking
   check → tests. Needs no DB, network or keys.
6. **CI**: `.github/workflows/roi-ranking-check.yml` now also runs the board check and tests.
7. **Registry and links**: `file_registry.json` regenerated; the master links index has a
   leaderboard entry.

## 3. Verified results (63 scored signals, 16 games, 31 markets)

Recomputed by the module **and** by a separate plain-CSV calculation in the test suite and
by a second p-value implementation (0.5236 both ways).

- Overall: net **−$1.65** on **$31.70** staked, ROI **−5.2%**, win rate 49.2%, p = 0.524.
- Groups: **0 of 26** ranked groups clear the Bonferroni bar.
- Strategy v1 BET: n=11, ROI +19.9%. v1 REJECT: n=48, ROI −8.4%. v2 BET: n=1 (+181%).
- Gates passed (exact): 9/10 +74.6% (n=8); 6/10 +7.1% (n=10); 8/10 −11.1% (n=16); 7/10 −16.2% (n=28).
- Fee sensitivity: assumed −5.2%, published centicent round-up −5.2%, whole-cent stress −6.2%.
  The assumed fee is not a material driver.
- Leave-one-out: BET ROI +35.8% (n=12) → +17.7% without the best BET signal (#106, +240%).
  The `roi_rank` headline "BET +35.8%" is therefore driven by one signal.

**Conclusion, stated plainly:** nothing here is a demonstrated edge. The sample is 16 games.
The best-looking groups are hypotheses for out-of-sample testing.

## 4. Data-quality issues found (not fixed here)

- **Signal 81** (`KXNBAGAME-26DEC25PHILAL-LAL`) has `market_prob = 0.000` with entry $0.02, the
  only row with a zero market price. Probably a missing quote. It contributes −106.9% to the
  per-signal table and should be checked against the raw market-price history.
- **15 of 16 games have both legs** in the sample. At most one leg can settle YES, so those rows
  are negatively linked. Treating them as independent overstates the evidence.
- **Re-signalling**: the same market is recorded on several cycles. The per-market view (§6 of
  the leaderboard) keeps the first signal only.

## 5. Open items (see also `LIMITATIONS_AND_FLAGGED_REVIEW.md`)

- `roi_rank__sh6cae3694` and `reports/ROI_ANALYSIS.md` remain DB-dependent and fail their check
  (pre-existing). Fix: freeze that pack's inputs the same way, or retire its check.
- Other reports (`ROI_BOTTOM_LINE`, `ROI_ANALYSIS`, `SIGNAL_ROI_RANKING`) use different fee or
  cost conventions. Their numbers are not wrong, but they differ from the leaderboard, which is
  the only one with a reproducible file behind every number.

## 6. Next checkpoint (for the next session)

1. Freeze `roi_rank__sh6cae3694` inputs (or retire its check), so every ROI report reproduces.
2. Investigate signal 81's zero market price against the raw price history.
3. Add a one-leg-per-game view (a frozen, stated rule for choosing the leg) as the primary
   independence check, next to the per-market view.
4. Re-export the snapshot on a schedule once more games settle, writing a new versioned
   snapshot rather than overwriting. Do not tune gates until resolved games roughly double.
5. Pre-register the one DIRECTIONAL candidate (`ev_per_contract ≥ 0.05`, n=17, 10 games) and test
   it only on signals collected after this snapshot's cut-off.
6. Not done in this session, still open from the directive: weather, culture, elections, politics,
   mentions and other non-sports categories; new live price collection; Kalshi demo execution
   (none was run; no credentials were used); GitHub Projects and Issues updates.

## 7. Checks run

- `python -m savehumanity.roi_board --check` → OK. `python -m savehumanity.roi_rank rank --check` → OK.
- `pytest tests/test_roi_board.py tests/test_roi_rank.py` → 45 passed.
- Full suite: the only failures are the two pre-existing `roi_rank__sh6cae3694` checks, which also
  fail on the base commit.
- `scripts/reproduce_roi_board.sh` → REPRODUCE OK.
