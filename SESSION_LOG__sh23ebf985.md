# SESSION_LOG__sh23ebf985 — ROI tables at the top of the repo (2026-12-29)

Branch `arena/23ebf985-savehumanity`, base `5b5a086` (main tip at start).

## Ask (verbatim core)

> Turn our ROI analysis into something simple to understand, with a way to
> reproduce the results, rank the best signals by ROI. Organize and provide
> easy clear to read tables at the beginning of the repository.
> (+ standing autonomous-execution / category-expansion directive.)

## What the audit found (before touching anything)

1. The engines were already strong — three independent ROI implementations
   (`signal_roi.py`, `roi_rank__sh6cae3694.py`, `roi_rank.py`) each with
   fingerprints/verifiers — but a reader opening the repo met **session
   changelog prose**, not tables, and then **four different headline ROIs**
   (−5.1% canonical, −5.2% snapshot, +27.7% ladder-BET, +40.5% recorded)
   with no reconciliation.
2. **Reproducibility was broken in practice**: `roi_rank__sh6cae3694 --check`
   failed, and 2 tests with it (`test_check_entrypoint_passes`,
   `test_committed_artifacts_match_recompute`). Root cause proven by
   recompute-diff: every number (counts 351/63/160/128, headline, by-strategy,
   144-config grid) was **identical**; only `db_sha256`/`finals_sha256`
   differed, because the live DB gains ticks between runs and the payload
   fingerprint included the file hashes. `signal_roi.py` had already solved
   exactly this ("informational") — the ladder engine hadn't.
3. **Snapshot engine was stale and its report missing**: `roi_rank` ranked an
   old frozen snapshot (51 settled / 297 stored) while the DB held 351/63,
   and `reports/ROI_RANKING.md` did not exist despite README + workflow
   linking to it.

## Changes

- `savehumanity/roi_rank__sh6cae3694.py`: fingerprint now covers numbers
  only — `db_sha256`/`finals_sha256` moved to `VOLATILE_KEYS` (still recorded
  in the payload as informational provenance); `_normalize_md` also scrubs
  the DB-hash prefix in the report header. Regenerated artifacts: payload
  `4dca033f…` → `79fa3cdd…`, **zero number changes** (diff = volatile fields
  + fingerprint only). `--check` now passes.
- `data/roi_dataset/*` + `reports/ROI_RANKING.md`: snapshot re-exported from
  the current DB (351 stored, 63 settled, 160 pending, 128 seed) and
  re-ranked (26-group Bonferroni family, 0 significant). Report file created.
- **New `savehumanity/roi_frontdoor.py`** — renders, from the three published
  payloads only (computes no new statistics):
  - `ROI.md` (repo root): bottom line → book table → **reconciliation table**
    (why the ROI numbers differ) → strategies ranked → best signals ranked →
    gates (count, per-gate diagnostics, BET/REJECT) → price bands → frozen
    144-config grid → snapshot-engine top groups → **category readiness**
    (weather/crypto/economics/…: settled markets vs pre-close quotes) →
    reproduce instructions + fingerprints.
  - The marked block at the **top of `README.md`** (condensed same tables).
  - `--check` = page == payloads; `--reproduce` = payloads == DBs (all three
    engine verifiers + page check, one PASS/FAIL table). Deterministic: no
    timestamps/absolute paths in output.
- README: stale "51 signals" honest-status paragraph replaced (numbers now
  live only in generated `ROI.md`); ROI section + Start-here list point to
  `ROI.md` first; session section added *after* the generated block so tables
  stay literally first.
- Tests: `tests/test_roi_frontdoor.py` (15 tests: formatting, determinism,
  reconciliation derivation incl. missing-group branch, README injection
  insert/replace/malformed, tmp-root write→check→tamper round-trip, reproduce
  with fake runner pass/fail, committed-page integration) + 2 fingerprint/
  normalize regression tests in `tests/test_roi_rank__sh6cae3694.py`.
- CI: `.github/workflows/roi-frontdoor.yml` (`--check` + `--reproduce`).

## Verified (this session)

- `python3 -m savehumanity.roi_frontdoor --reproduce` → 4/4 PASS
  (canonical `REPRODUCTION MATCH`; ladder `REPRODUCE OK`; snapshot
  `check OK`; page `match`).
- Headline (live, from `ROI.md`): 63 resolved / 31W-32L, −$1.65 on $32.65,
  ROI −5.1%, p=0.654 — indistinguishable from zero. Best strategy by the
  canonical rule is still `…-v1` at n=59, ROI −5.1% (not significant);
  `…-v2` n=4 is `NO EVIDENCE`. Gate hints (`risk_limits` +44.2pts,
  `edge_ev` +34.3pts, `edge_vs_market` −38.8pts) remain directional only.
- Full test commands in the session transcript; targeted ROI suites green.

## Not done / next (in priority order)

1. **Grow resolved n** (160 pending vs 63 resolved): run the scheduled
   read-only backfill (`.github/workflows/h2f9a7c3d15__roi_ranking.yml`);
   Kalshi egress is unavailable from this sandbox, so live collection runs
   via Actions with demo secrets. Do not tune thresholds at n=63.
2. Category expansion stays blocked on pre-close price capture (`ROI.md` §9:
   only NBA has >0 meaningful pre-close quotes; weather/crypto/economics = 0
   usable). Fix capture first; the same front door ranks new categories with
   no new math once signals+settlements exist.
3. Optional follow-up: `signal_roi` payload is the only engine not refreshed
   this session — its fingerprints still verify, so no action needed.

## Resume point

`python3 -m savehumanity.roi_frontdoor --reproduce` is the single health
check. If it fails: regenerate the failing engine (command printed in
`ROI.md` §10), then `python3 -m savehumanity.roi_frontdoor`, commit together.
