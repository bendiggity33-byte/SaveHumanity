# Session log — arena/13ac1dde-savehumanity ("Kalshi github 4.0")

Ask: make the ROI analysis simple to understand, easy to reproduce, ranked
by ROI, with clear-to-read tables at the beginning of the repository.
Standing directives (demo-only Kalshi, autonomous execution, freeze-and-test,
leaderboard) unchanged and respected: no orders, no network, read-only.

## Diagnosis (verified, not assumed)

Three ROI engines already existed and were kept (no new math invented):

| Engine | Question it answers | Status on arrival |
|---|---|---|
| `savehumanity/roi_rank__sh6cae3694.py` (ladder replay R1–R6) | what the staking ladder would have made | `--check` **FAILED** (payload mismatch) |
| `savehumanity/signal_roi.py` (1-contract, published fees) | equal-weight cross-check | `--verify` REPRODUCTION MATCH |
| `savehumanity/roi_rank.py` (snapshot ranking) | frozen-snapshot groups | `rank --check` OK |

Drift root cause: `data/savehumanity.db` / `data/savehumanity.sqlite3` had
new price-snapshot commits after the ladder artifacts were generated.
Regeneration (`python3 -m savehumanity.roi_rank__sh6cae3694`) changed only
DB hashes + payload fingerprint + timestamp — **every ROI number was
identical** (63 settled / 16 games; stored-BET +$8.57/+27.7%; all-settled
+$7.34/+11.9%; 1-contract −$1.65). New payload sha256 `373940f5…`.

The discoverability gap: the ranked tables lived in
`reports/ROI_ANALYSIS.md`; the README head was session-history prose whose
counts had already drifted (e.g. pending/synthetic numbers from an earlier
snapshot).

## Change shipped

1. **`savehumanity/roi_frontpage.py`** (new, read-only) — renders a
   generated block from the two committed payloads only. Tables:
   (1) headline R1/R3/R4 + 1-contract cross-check with verdicts,
   (2) **every settled BET signal ranked by realized ladder ROI** (12 rows,
   best #106 `KXNBAGAME-26DEC27OKCHOU-OKC` +239.9%, all $ columns shown so
   longshot ROI% cannot be misread as skill),
   (3) strategies ranked by ROI with 1-contract verdicts (v2 +39.4% on n=4
   = NO EVIDENCE; v1 +6.8% ladder, −5.1% 1-contract = not significant),
   (4) frozen 144-config gate grid: 0 STABLE, 0 Bonferroni-significant,
   (5) category coverage (only NBA scored; weather/politics/etc. have
   settled markets in DB but no signals yet — honest expansion status).
   Plus a copy-paste reproduce box and payload fingerprints. No wall-clock
   in the block → `--check` is deterministic.
2. **README.md** — block inserted between markers immediately after the
   intro + DEMO banner, i.e. the first thing a visitor sees; plus a short
   session-history entry for this change.
3. **CI** — `.github/workflows/roi-reproduce__sh6cae3694.yml` now also runs
   `roi_frontpage --check`, triggers on `README.md` / the new module/tests,
   and runs the new tests. `scripts/reproduce_roi.sh` runs all three
   reproduce checks + both test files.
4. **Refreshed artifacts** — `reports/ROI_ANALYSIS.md`,
   `data/roi_rankings__sh6cae3694.json` regenerated against current DBs
   (CSV unchanged in content).
5. **Tests** — `tests/test_roi_frontpage.py` (10 tests: ranking order,
   REJECT exclusion, pipe escaping, determinism, marker surgery
   idempotence, committed-payload ↔ README invariant).

## Verification (all run this session)

- `python3 -m savehumanity.roi_rank__sh6cae3694 --check` → OK (was FAIL)
- `python3 -m savehumanity.signal_roi --verify` → REPRODUCTION MATCH
- `python3 -m savehumanity.roi_rank rank --check` → OK
- `python3 -m savehumanity.roi_frontpage --check` → OK; tamper test in suite
- `bash scripts/reproduce_roi.sh` (venv python) → REPRODUCE OK
- Full suite `pytest tests/ -q` → initially 2 failures, both
  `file_registry.json` currency tests (the registry must match the tree);
  regenerated via `savehumanity.ids.write_registry` (2,609 files, 0
  collisions) → both green, full suite green on re-run.

## Honest bottom line (unchanged by this session)

Nothing here is a discovered edge. The same settled set is +27.7% under the
ladder on the 12 BET picks and −5.1% (p=0.65) equal-weighted across all 63
signals. Binding constraint = 16 distinct settled games; need ≥30 before
any ROI rank is promotable. Next highest-value work remains settlement
backfill (more verified outcomes), then re-running this same front page —
the tables update themselves via the two regenerate commands.

Also fixed a broken link: older README sections point at
`reports/ROI_RANKING.md`, which did not exist on disk. It is the snapshot
engine's own output, so it was generated with
`python3 -m savehumanity.roi_rank rank` (ranking CSV/JSON/manifest
unchanged — only the missing report was written; independently agrees:
−5.2% flat-stake on its 51-signal snapshot vs −5.1% 1-contract, fee
treatment aside). FLAGGED FOR REVIEW: none new.
