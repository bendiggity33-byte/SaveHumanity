# Session log — arena/bd8d5c86-savehumanity (2026-12-29)

**Ask (repeated standing directive, “Kalshi github 4.0”):** turn the ROI
analysis into something simple to understand, reproducible end-to-end, ranked
by ROI, with clear tables at the beginning of the repository.

## Audit (what actually existed)

Three independent ROI implementations were already on `main`, all measuring
the same 63 settled signals three different ways:

| System | Module | Report | State at session start |
|---|---|---|---|
| A: 1-contract, published fee, BH q-values | `savehumanity/signal_roi.py` | `reports/SIGNAL_ROI_RANKING.md` + `ROI_BOTTOM_LINE.md` | `--verify` PASS |
| B: flat-stake snapshot export→rank, Bonferroni | `savehumanity/roi_rank.py` | `reports/ROI_RANKING.md` | **report missing**; snapshot stale (51 settled / 297 rows vs canonical 63 / 351); `rank --check` PASS only because it never looks at the DB |
| C: ladder-stake replay, R1–R6 taxonomy | `savehumanity/roi_rank__sh6cae3694.py` | `reports/ROI_ANALYSIS.md` | **`--check` FAIL on clean checkout** — fingerprint hashed whole-DB SHA-256s; all numbers bit-identical, only file hashes/timestamp had moved (verified by regenerating to /tmp and diffing) |

README top was session chronology; no generated summary existed anywhere.

## Changes (additive; nothing frozen touched)

1. **C fingerprint fix** (`savehumanity/roi_rank__sh6cae3694.py`): added
   `db_sha256`, `finals_sha256`, `db_path`, `finals_path`, `payload_sha256`
   to `VOLATILE_KEYS` so the payload fingerprint covers computed numbers
   only (DB hashes still published in payload/report). Also fixed a latent
   crash: `Path.relative_to(ROOT)` in `main()` raised `ValueError` for
   output paths outside the repo (found probing with /tmp outputs).
   Regenerated `reports/ROI_ANALYSIS.md` + `data/roi_rankings__sh6cae3694.json`
   — diff confirms numbers unchanged (63 settled, stored-BET +$8.57/+27.7%,
   one-contract −$1.65), only timestamps/hashes moved. `--check` now PASS.
2. **B refresh**: `roi_rank export` + `roi_rank rank` against the canonical
   DB (read-only verified by before/after DB hashes). Snapshot now
   351 rows (63 settled / 160 pending / 128 seed-excluded, sha256
   `c0f4c1a1…`); `reports/ROI_RANKING.md` regenerated (was a broken link);
   flat-stake NBA ROI −5.2% on the same 63 (cross-check vs A −5.1% differs
   only by the documented fee/stake definition).
3. **Front door** (`savehumanity/roi_simple__shbd8d5c86.py`): loads the
   three payloads, renders cross-checks (universe 63=63=63; one-contract
   net −$1.65=−$1.65; flat ROI within 0.5pt), adds first-signal-per-ticker
   de-duplication (n=31 tickers, net −$0.86, ROI −5.4%), and writes:
   - generated block at the **top of README.md** (markers
     `ROI-SIMPLE:BEGIN/END`, inserted before all session chronology),
   - `reports/ROI_SIMPLE.md` (standalone, adds gate-count, single-gate,
     BET-vs-REJECT, category and calibration tables),
   - `data/roi_simple__shbd8d5c86.json` (numbers fingerprint; excludes
     wall-clock/input-path fields).
   `--check` verifies payload+page+README block and re-runs all three
   underlying systems via subprocess; exit 1 names the drifting check.
4. **Automation**: `scripts/reproduce_roi_all__shbd8d5c86.sh` (front-door
   check + all four ROI test suites) and
   `.github/workflows/roi-simple__shbd8d5c86.yml`.
5. **Docs/log**: README session section (after the generated block),
   `docs/ROI_IN_60_SECONDS.md` pointer, LIMITATIONS entry L-bd1, SUGGESTIONS
   S-bd1..S-bd4, this log. `file_registry.json` regenerated via
   `savehumanity.ids.write_registry`.

## Verification

- `python3 -m savehumanity.roi_simple__shbd8d5c86 --check` → PASS
  (front door + signal_roi --verify + ladder --check + flat rank --check).
- `bash scripts/reproduce_roi_all__shbd8d5c86.sh` → PASS (76 ROI-suite tests).
- Full suite: **1790 tests collected, all passing** (xfails expected, no failures).
- No Kalshi credentials exist in this sandbox (egress is allow-listed), so no
  live demo-API check was run here; that path remains CI/secrets-only by design.
- DB SHA-256 unchanged before/after every generator run (read-only proof).
- Negative tests: tampering the generated page or a cross-check input
  flips `--check`/unit assertions to FAIL (in `tests/test_roi_simple__shbd8d5c86.py`).

## Honest status / next constraint

No strategy is promotable: canonical 1-contract ROI −5.1% (n=63, 16 games,
p=0.65); recorded demo trades +40.5% on n=5 means nothing yet; ladder
stored-BET +27.7% on n=12 is indistinguishable from break-even. The single
binding constraint is still settled sample size (160 pending). The
scheduled read-only resolution backfill
(`scripts/h9b7e2d5c481__backfill_signal_resolutions.py`) remains the highest
-value next step; thresholds must not be tuned until resolved n at least
doubles. Demo-only throughout; no orders placed; no frozen preregistration
modified (C fingerprint change affects only that module's own payload hash,
documented in its `VOLATILE_KEYS` comment).
