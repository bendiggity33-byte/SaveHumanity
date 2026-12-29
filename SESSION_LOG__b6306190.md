# Session log — arena/b6306190-savehumanity (sh b6306190), 2026-12-29

Branch: `arena/b6306190-savehumanity`, from `6c567ea` on `main`. Demo-only throughout.
No orders placed, no credentials used, no Kalshi calls (sandbox egress is limited to
github/pypi, so no live market data was collected in this session).

Directive ("Kalshi github 4.0"), this turn's concrete ask:
1. make the ROI analysis simple to read;
2. make it reproducible with one command;
3. rank the best signals by ROI;
4. put clear, readable tables at the beginning of the repository.

## Baseline (verified, not assumed)

- Working tree clean at `6c567ea`.
- `python3 -m savehumanity.signal_roi --verify` → **REPRODUCTION MATCH** (exit 0).
- `python3 -m savehumanity.roi_rank__sh6cae3694 --check` → **FAILED** (exit 1), and
  `tests/test_roi_rank__sh6cae3694.py` had 2 failing tests. The numbers were right; the
  *fingerprint* was wrong. `payload_sha256` hashed the raw bytes of `data/savehumanity.db`
  and `data/savehumanity.sqlite3`. Automation rewrites those files every cycle (new price
  ticks, ledger rows), so the check failed with no ROI number changed. Diagnosed by diffing
  the committed payload against a fresh recompute: the only difference was `finals_sha256`
  plus the (excluded-in-print) `db_sha256`.
- Full suite, first run after this session's code edits and before the registry regeneration:
  1,805 collected; 2 failures, both the file-registry check, caused by the edited code files
  (fixed by regeneration below).

## What was built

1. **Fingerprint contract** (`savehumanity/roi_rank__sh6cae3694.py`), same vocabulary as
   `signal_roi`:
   - `input_fingerprint` = hash of the rows consumed (settled signals with evidence,
     recorded demo trades, counts). Changes only when consumed data changes.
   - `result_fingerprint` = hash of every number produced.
   - `payload_sha256` = hash of the two; the single pass/fail value.
   - Raw DB/finals byte hashes and paths are recorded but **not** fingerprinted.
   - `--check` now names which kind of drift occurred (consumed rows vs. code/assumption).
   - Markdown comparison masks the informational raw hashes on both sides.
   - Fixed a latent crash: `compute()` called `relative_to(ROOT)` on out-of-tree DB paths.
   - Pipes inside gate-config names are escaped in the Markdown table (they broke rendering).
   - Append-only history `data/roi_history__b6306190.jsonl`, one line per distinct result
     fingerprint (an unchanged run never duplicates).
2. **Front page** (`savehumanity/roi_front_page.py`, new). Generates the block between
   `<!-- ROI-FRONT-PAGE:START/END -->` at the top of `README.md` from the committed JSON
   artifacts only. Eight sections: bottom line; headline R1–R5; strategies ranked by ROI;
   top 10 and worst 5 signals ranked by ROI; gate-count performance; BET vs REJECT;
   category/sport coverage; top 5 of 144 gate configs; cross-check and reproduce commands.
   - Exact two-sided Student-t p-values (regularised incomplete beta; no SciPy).
     Shown for n≥30 only. Groups under 30 are labelled DIRECTIONAL and sort below ranked
     groups.
   - `--check` fails if the README block is stale.
3. **One reproduce command** (`scripts/reproduce_roi.sh`): ROI recompute check →
   independent `signal_roi --verify` → README freshness check → 42 invariant/unit tests
   (pytest, or unittest fallback). Verified on the venv (pytest) and on system Python
   (unittest).
4. **CI** (`.github/workflows/roi-reproduce__sh6cae3694.yml`) now runs that script, and its
   path triggers include `README.md`, the front-page module, and the cross-check module.
5. **Tests** (`tests/test_roi_front_page__b6306190.py`, new, 25 tests): exact t-values,
   money/pipe formatting, README splice, the fingerprint contract on a *temporary copy* of
   the real DB (an unrelated price-tick write must not change any fingerprint; changing a
   settled signal's price must change the input fingerprint), history append, and an
   integration check that the README block equals a fresh render.
6. **File registry** regenerated with the documented `write_registry` call, which fixed
   the 2 failing registry tests.

## Results (recomputed from the committed DB, 2026-12-29)

- 63 settled signals, 16 games, 31 tickers. One contract each: **−$1.65** on $31.70 entry
  cost, ROI **−5.2%**, p = 0.656.
- Stored BET picks at settlement (1-unit ladder): **+27.7%** on 12 bets.
  REJECT decisions: **−4.0%** on 51 signals.
  Every settled signal through the ladder: +11.9% on 24 staked bets.
- Gate grid (144 frozen configs): **0 STABLE, 0 Bonferroni-significant**.
- Groups with n≥30 and p<0.05: **0**.
- Cross-check against `signal_roi`: settled n and one-contract P&L **agree**. ROI differs
  only by the fee in the denominator (−5.2% vs −5.1%). p differs only by exact-t vs normal
  approximation (0.656 vs 0.654). Both differences are documented in the README block.
- Only one category has any settled signals: NBA game-winner markets. Weather, Economics,
  Crypto, Esports, NHL, Perps and others have settled markets in the DB but **no signals**,
  so they have no ROI yet. The coverage table in the README shows this.

**Honest reading:** nothing here is a demonstrated edge. The BET-vs-REJECT gap is the most
interesting hint, and it rests on 12 bets.

## Verification performed

- `bash scripts/reproduce_roi.sh` → exit 0 (venv/pytest, and system/unittest).
- Four ROI test modules: 91 tests (25 front page, 17 `roi_rank__sh6cae3694`, 35 `signal_roi`
  `sh214a4f89`, 14 `roi_rank`).
- Full suite after the registry regeneration: **1795 passed, 1 skipped, 4 xfailed, 5 xpassed, exit 0** (1805 collected). The 2 registry failures from the first run are gone.
- Parallel-session check: about ten open PRs from other sessions target the same ROI
  front-door scope (#349–#352 and others, including this branch's neighbours). Nothing was
  closed or modified. Flagged in the PR body and in `LIMITATIONS_AND_FLAGGED_REVIEW.md`.

## Not done in this session (honest gaps)

- **No new data collected.** Sandbox egress excludes the Kalshi API. The scheduled
  resolution backfill runs only in GitHub Actions with secrets. This session did not run it
  and did not inspect its logs.
- **Only NBA signals exist.** The directive's weather / politics / elections / mentions /
  culture categories have settled markets in the DB but no signals, so no category ROI can
  be measured yet. Next step: have the model emit signals for those categories, then
  backfill their resolutions.
- Sports player-prop and injury inputs, the full simulation library, and demo-order
  execution were not extended this session. They are outside the ROI-presentation ask.

## Resume here (checkpoint for the next session)

1. `bash scripts/reproduce_roi.sh` — confirm the baseline is green.
2. `python3 -m savehumanity.roi_rank__sh6cae3694` then `python3 -m savehumanity.roi_front_page`
   after any DB refresh. Commit `data/roi_rankings__sh6cae3694.json`, the CSV,
   `reports/ROI_ANALYSIS.md`, `data/roi_history__b6306190.jsonl` and `README.md` **in the
   same commit**. `--check` will name the drift.
3. The binding constraint is sample size (63 settled signals, 16 games). Do not tune
   thresholds until settled n at least doubles.
4. Open decision for the owner: which of the overlapping ROI front-door PRs becomes canonical.

## Files touched

- `savehumanity/roi_rank__sh6cae3694.py` (fingerprint contract, path fix, pipe escape,
  history append)
- `savehumanity/roi_front_page.py` (new)
- `tests/test_roi_front_page__b6306190.py` (new)
- `scripts/reproduce_roi.sh`, `.github/workflows/roi-reproduce__sh6cae3694.yml`
- `README.md` (block at top + history note)
- Regenerated: `reports/ROI_ANALYSIS.md`, `data/roi_rankings__sh6cae3694.json`,
  `data/signal_roi_rankings__sh6cae3694.csv` (unchanged), `file_registry.json`
- New: `data/roi_history__b6306190.jsonl`, this log, `LIMITATIONS_AND_FLAGGED_REVIEW.md`
  section, `SUGGESTIONS_AND_CHANGES.md` rows
