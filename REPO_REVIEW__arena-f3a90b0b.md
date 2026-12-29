# Repo review — arena/f3a90b0b-savehumanity (2026-12-29)

Scope: whole-repo health check, secrets posture, test baseline, and the
highest-value fixes. Demo/paper Kalshi only; no real-money path exists in code.

## Secrets posture (verified, not assumed)

- `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` are read from the environment only
  (GitHub Actions secrets). No key values are present in tracked files.
- `tests/test_no_secrets.py` passes: no complete PEM private-key block in the
  tree, no vendor token patterns (`ghp_`, `github_pat_`, `sk-`, `AKIA`).
- `.gitignore` covers `.env`, `*.pem`, `*.key`, `kalshi_private_key*`,
  `kalshi-private-key*`, and `.venv/`.
- Per your note, key rotation is not treated as an open action item.

## Baseline test run

`pytest tests/` (Python 3.11, fresh venv): all pass except 2 tests in
`tests/test_roi_rank__sh6cae3694.py` (`--check` drift).

## Finding and fix applied

**Stale ROI artifacts (fixed).** `data/roi_rankings__sh6cae3694.json` and
`reports/ROI_ANALYSIS.md` were generated against an older DB hash. Since then,
live Actions cycles committed a new `savehumanity.db` and `savehumanity.sqlite3`,
and one more demo trade was recorded (26 → 27 demo trades).

- Checked field by field: all settled-signal numbers, headline ROI values,
  and counts are identical. Only the input hashes, `demo_trades`, and the
  wall-clock timestamp changed.
- Fix: regenerated with `python3 -m savehumanity.roi_rank__sh6cae3694`.
  `--check` now returns `REPRODUCE OK`.

## Verified healthy

- CI seed smoke run: 8 signals, 0 bets, no errors (provenance blocks bets).
- Kalshi read/trade host routing (410 fix) is implemented and tested
  (checkpoint item 1 is done in code).
- README's −5.1% is the flat one-contract baseline (−$1.65 on $32.65). It is
  consistent with `ROI_ANALYSIS.md`, which states the same baseline.

## Recommendations (not implemented — need an owner decision)

1. **CI gate fights the live cycle.** Every live run commits a new DB, so the
   `--check` test on `main` will fail again on the next cycle. Options:
   (a) run `--check` only as an informational step, or (b) have the cycle
   regenerate the ROI artifacts in the same commit. Pick one.
2. **Duplicate code trees.** `src/` (~70 archived files) and
   `savehumanity_534a81c9/` are copies of the core package. Consolidating them
   will reduce drift risk, but it's a large change, so it should be a separate,
   reviewed PR.
3. **Repo sprawl.** There are 60+ workflow files and ~35 session logs at the
   root. The canonical-workflow consolidation (S36) is the right place to prune.
4. **Open suggestions with clear next steps** (from `SUGGESTIONS_AND_CHANGES.md`
   and the checkpoint): S37 (audit the live slate path for the [0.05, 0.95]
   price-integrity precondition — the backtest shows artifact-price bets),
   S40 (tick short-dated series near settlement), S39 (NCAA ingestion). These
   change data or strategy, so they need their own sessions and, for the
   strategy items, pre-registration.
