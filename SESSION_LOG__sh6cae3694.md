# Session log — arena/6cae3694-savehumanity (sh6cae3694), 2026-12-29

Branch: `arena/6cae3694-savehumanity` (from `c2d5826` on main). Demo-only throughout;
no orders placed, no network calls to Kalshi/ESPN (sandbox egress), no credentials used.

Directive (Kalshi github 4.0): turn the ROI analysis into something **simple to
understand**, with **a way to reproduce the results**, and **rank the best signals by
ROI**. Autonomous decision-making per standing directive; all choices documented here.

## Baseline (verified, not assumed)

- Committed tree clean at `c2d5826`. Canonical `data/savehumanity.db` sha256
  `dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c` — **not** the
  `58b8d3c2…` pinned in the sh5b82e809 frozen replay/report. The DB still
  reproduces that report's headline exactly (51 settled / 14 games; stored-BET
  +$2.13 on $23.70; 4 wins; p=0.83), so the ROI report pins the *current* hashes
  instead of editing a frozen artifact.
- `data/savehumanity.sqlite3` (ESPN finals fallback) sha256
  `8d4e4f2736f74d89fd0f25123f94e592abad2b389fab0268fcfd69acedd32c89`.
- **Mid-session:** `main` advanced (`8d8f4d2` live-tracking ticks, `365aa9a` SH v4
  cycle collect, `e348868` price ticks) and was merged into this branch to make
  PR #339 mergeable. The live cycle re-committed both DBs (main DB now
  `23fed6931d32e4938c027bca290d436bcd95d5f8ba54adcc613fc59e962a3465`; finals DB
  now `4627bd75b8dfa680bc09482088b6e1d3a3d5d6c24013fa17b455f591e4fdbd33`).
  Settled outcomes were unchanged (51 signals / 14 games / 25 wins / +$2.13);
  market marks/ticks grew (46,063 markets). **ROI artifacts were regenerated on
  the merged tree** (fingerprint `d4b7bf90339d79fe…`, previously `a9caaddf…`),
  as were `file_registry.json` (2418 files) and the doc references.
- Full test suite green at start (1587 passed / 1 skipped / xfail-xpass as marked);
  3 collection errors for missing optional deps (`cryptography`, `requests`,
  `websockets`) — installed from PyPI, after which 1588 passed.

## What was built

1. **`reports/ROI_ANALYSIS.md`** — the ROI analysis for humans:
   - §0 30-second version with the honest bottom line (nothing promotable; the
     ranking is a hypothesis ordering, not discovered edge);
   - §1 R1–R6 taxonomy separating recorded PnL / hold-to-settlement counterfactual /
     stored-BET ladder replay / all-settled replay / per-contract baseline /
     model-implied — the one conceptual fix that makes prior reports confusing;
   - §2 headline table (R1–R5) with per-ticker dedup sensitivity;
   - §3 best signals by realized ROI (3a: system BET picks 10/10 ranked; 3b: top 15
     of all 51) — the requested signal ranking;
   - §4 frozen 144-config realized grid, top 10, guardrails (0 STABLE / 0 Bonferroni);
   - §5 strategies realized vs model-implied;
   - §6 slices by decision / gates-passed / category / side;
   - §7 reproduce-me instructions; §8 what changes the ranking; §9 audit appendix.
2. **`savehumanity/roi_rank__sh6cae3694.py`** — single generator; read-only; computes everything
   from the committed DBs; emits the md/csv/json; `payload_sha256` fingerprints every
   number (wall-clock excluded → reruns fingerprint identically — verified by
   `--check` exit 0 twice, and byte-identical md/csv modulo the normalized
   `run at` timestamp). Reuses the frozen settlement-replay helpers
   (`resolve_signal`, `stake_bet`, `frozen_grid`, `summarize_bets`) so this report
   cannot silently disagree with `SETTLEMENT_REPLAY__sh5b82e809.md`.
3. **`data/signal_roi_rankings__sh6cae3694.csv`** — all 51 settled signals ranked by
   realized ladder ROI (total order; ties → PnL → signal_id; unstaked rows last).
4. **`data/roi_rankings__sh6cae3694.json`** — full payload incl. demo trades,
   slices, grid top-10, counts, input hashes, `payload_sha256`.
5. **Reproducibility gates**: `python3 -m savehumanity.roi_rank__sh6cae3694 --check`;
   `scripts/reproduce_roi.sh` (bash sugar; python module is the cross-platform
   canonical entry); CI workflow `.github/workflows/roi-reproduce__sh6cae3694.yml`
   (path-scoped; read-only; no secrets); `tests/test_roi_rank__sh6cae3694.py` (17 tests:
   pure helpers + invariants pinned to the committed DB: 297/51/14/25,
   stored-BET +2.13, grid guardrails, artifact-fingerprint equality).
6. **`file_registry.json` regenerated** via `savehumanity.ids.write_registry`
   (2416 files; +14 vs committed — 6 new artifacts of this session + **8 files that
   were tracked but missing from the committed registry**, incl.
   `data/injuries/*20261229T053110Z.json` and
   `reports/trade_analysis_report_20261229_sh23c06cc66c8c1.md`; pre-existing drift,
   now fixed). Collisions: 0.

## Verification

- `python3 -m savehumanity.roi_rank__sh6cae3694` → fingerprint `d4b7bf90339d79fe…` (post-merge
  regeneration; pre-merge `a9caaddf…` over DB `dd56cf…`)
- `python3 -m savehumanity.roi_rank__sh6cae3694 --check` → `REPRODUCE OK` (exit 0), twice.
- `bash scripts/reproduce_roi.sh` → `REPRODUCE OK`.
- `python3 -m pytest tests/ -q` → **1588 passed, 1 skipped, 4 xfailed, 5 xpassed**.
  (Fixed en route: optional deps missing in sandbox; `test_registry_current…`
  failed because the committed registry predates my new code files —
  resolved by regenerating the registry, not by editing the test.)
- Cross-check: stored-BET ladder replay matches the frozen sh5b82e809 report
  (+$2.13 / $23.70 / 40% win) — same DB content, same helpers.

## Deviations / notes

- The sh5b82e809 frozen replay's DB hash does not match the committed DB
  (`58b8d3c2…` vs `dd56cf…`); this session does **not** rewrite that frozen
  artifact or its report. The new report pins current hashes and documents the
  drift (also in LIMITATIONS_AND_FLAGGED_REVIEW.md this session).
- R1 (recorded demo PnL) remains n=2 closed trades (−$0.59, −12.2% ROI); R2
  hold-to-settlement counterfactual of actual trades nets **+$4.69** over 9
  resolved trades (4 wins) — counterfactual, recorded exits stand.
- R4 (all-settled ladder) says +$8.59 on $47.22 (+18.2%), driven by 10 staked
  REJECT signals outperforming 10 staked BETs (+$6.46 vs +$2.13) — a diagnostic
  about the model undervaluing winners, not a license to bet everything.
- Windows: `scripts/reproduce_roi.sh` is bash sugar; the canonical cross-platform
  entry is `python -m savehumanity.roi_rank__sh6cae3694` (documented in the report §7).
- Manifest (`FILE_MANIFEST.json`) not regenerated — owned by the integration step
  per project protocol; new files registered in `file_registry.json` (which the
  integration test enforces) and listed in the session report instead.

## Flagged for review

See `LIMITATIONS_AND_FLAGGED_REVIEW.md` (2026-12-29 sh6cae3694 section): DB/frozen-spec
hash drift; R5 per-contract sanity (−$1.33 while ladder is +$8.59 — staking explains
the gap, but both rest on 14 games); R2 counterfactual vs recorded exits divergence;
fees still ASSUMED; manifest regeneration deferred to integration.

## Next highest-value steps (unchanged priorities)

1. Live/Actions cycles must keep ingesting KXNBAGAME resolutions/finals; re-run the
   frozen replay as games accrue; ≥30 distinct settled games before any promotion.
2. Wire `roi_rank --check` into the canonical daily workflow once it is stable
   (path-scoped workflow added here; canonical owner to adopt).
3. Verify Kalshi fee schedule vs ASSUMED 7% of price×(1−price).
4. Resolve RISK_LIMITS / AGREEMENT semantics via pre-registered v3 (S17/S24 queue).

## Addendum — merging main (PR #339 was blocked on conflicts)

`gh pr merge 339 --merge` refused: `file_registry.json` conflicted with main's
live-cycle commits. Resolution (staying on this branch): `git merge origin/main`,
regenerate `file_registry.json` via `savehumanity.ids.write_registry` from the
merged tree (2418 files, 0 collisions), then **regenerate the ROI artifacts on
the merged databases** (fingerprint changed; settled outcomes identical), then
update doc hashes. Registry regeneration happened twice (once before, once after
the ROI artifacts changed content). Frozen settlement-replay artifacts still
untouched. Re-verified after the merge: `--check` → OK; full suite green
(see below). The 8 tracked-but-unregistered files discovered pre-merge remain
registered post-merge.

## Addendum 2 — parallel ROI pack landed on main mid-merge; additive coexistence

While resolving the second main merge (PRs #327/#329, then #333), PR #333
(session `arena/2d33ae93-savehumanity`, "ROI ranking: reproducible snapshot,
ranked report, CI check") landed `savehumanity/roi_rank.py`,
`tests/test_roi_rank.py`, `reports/ROI_RANKING.md`, `data/roi_dataset/` and
`.github/workflows/roi-ranking-check.yml`. Repo convention ("shared module
names take main's versions; parallel packs coexist additively under unique
names") was applied:

- main's `savehumanity/roi_rank.py` + `tests/test_roi_rank.py` kept as-is
  (canonical names); my implementation renamed to
  `savehumanity/roi_rank__sh6cae3694.py`, test to
  `tests/test_roi_rank__sh6cae3694.py`.
- My artifacts (`reports/ROI_ANALYSIS.md`, `data/{roi_rankings,signal_roi_rankings}__sh6cae3694.*`,
  `scripts/reproduce_roi.sh`, `.github/workflows/roi-reproduce__sh6cae3694.yml`)
  are additive and untouched in spirit; all self-references renamed.
- My report's appendix cross-references their pack for A-B comparison; they do
  flat-stake + export/snapshot, this pack does staking-ladder + recorded-trade
  economics + slices + R1–R6 taxonomy.
- Artifacts regenerated under the renamed module (fingerprint
  `d4b7bf90339d79fe…`, was `9e195e29…`/`a9caaddf…`). Settled numbers unchanged
  throughout: 51/14/25 wins, stored-BET +$2.13 on $23.70.
- git note: in the pending merge commit, main's two shared-name files were
  staged verbatim (`git checkout origin/main -- …`) after confirming git's
  ort merge had staged my side — their work must not be silently discarded.

## Addendum 3 — third DB drift (resolution backfill), numbers stable

Main advanced again during merge resolution (PR #338 + `0ad8898f` ROI resolution
backfill; main DB sha256 now `6c7b0436e99681fea171aed4271c70af4e1953e6f4078447615d07d68f25328d`).
Regenerated artifacts on the merged tree: fingerprint
`d4b7bf90339d79fe16e87b0efa76d0d4726f452c90bac12088a6dd7e39104417`.
Settled outcomes identical again (51/14/25 wins; stored-BET +$2.13 on $23.70;
grid 0 STABLE/0 Bonferroni) — the drift only touches market marks/ticks and
registry inputs. `--check` OK; frozen artifacts untouched.

## Addendum 4 — fourth DB rotation during merge resolution; sample grew to 63 settled

While re-merging main to unblock PR #339, the resolution backfill that landed on
main (PRs #338/#343/#346, `0ad8898f` + collection cycles) had resolved **12 more
signals: 51 → 63 settled (wins 25 → 31), games 14 → 16, tickers 27 → 31**;
stored signals 297 → 351; synthetic-excluded 120 → 128; unresolved 126 → 160.
Headlines moved: recorded demo trades n=5 (+$5.95 / +40.5%), hold-to-settlement
+$8.52 / 12 resolved, stored-BET replay **+$8.57 on $30.91 (+27.7%, 12 bets,
41.7% wins)**, all-settled ladder **+$7.34 on $61.73 (+11.9%)**, R5 one-contract
−$1.65, grid 144 configs 0 STABLE / **120 net-positive** / 0 Bonferroni.
Nothing promotable at this n — verdict unchanged.

Fingerprint `180c8b1f1577a3f644d6e8663b728708000f3bd5475bc415cf4b03de8d140b77`;
DB sha256 `ad244c42f605ffca1bc0e85e43568d6bd6fc9d5a57dd838077bdacb282446f6b`
(finals DB `4627bd75…` unchanged). Pinned-invariant tests updated to the new
sample (351/63/128; 16 games/31 tickers/31 wins; stored-BET $8.57/$30.91; R4
$7.34). Module templates de-hardcoded (stale n=2/n=10 "tiny and negative" prose
now derived from the data).

**Also fixed a real integrity defect:** commit `9bfc69f0` had captured the
*synthetic no-data* `reports/ROI_BOTTOM_LINE.md` — the full pytest suite rewrites
that file in the repo root (`signal_roi.ROOT` is hardwired to the repo), and the
pre-commit `git add -A` staged the rewrite over the merge's correct copy; the
committed `file_registry.json` still hashed main's blob, so the committed tree
was inconsistent. `b30817eb` restores main's blob (51 settled, ROI −5.1%).
Process rule going forward: run the suite first, **then**
`git restore reports/ROI_BOTTOM_LINE.md` (or take origin/main's copy), **then**
regenerate `file_registry.json`, **then** commit without another suite run.
Main churned again to `22880578` (PR #346) during this very session; the next
merge cycle will likely rotate the DB again. **Correction to the fixed-defect
note above:** the subsequent `git merge origin/main` found origin/main carrying the
SAME no-data brief blob (`b6574ce3` — written there by the same pytest-clobber
foot-gun in main's own automation), so add/add resolved clean to main's content;
the merge stages `b6574ce3` and my branch's diff vs main on that path is zero.
The defect lives upstream now; fix ownership sits with main's ROI pack session.

## Addendum 5 — input-hash rotation by main's `settlement run 2026-12-29` (162871d3)

While PR #339 was still open, main landed a settlement run (`162871d3`, plus
`283936c7` PR #348 and `7a477f71` "regenerate ROI artefacts (continuity OK, 63
resolved intact)"). The merged DB is now sha256 `4b7af8fb267386815e5ee79bcf5641e279f523a840eb087037923bab372e0de5`.
Resolutions are byte-identical in outcome (63 settled / 16 games / 31 wins;
R3 +$8.57 on $30.91; R4 +$7.34 on $61.73; grid 0 STABLE / 120 net-positive /
0 Bonferroni; `signal_roi_history` continuity intact) — only the DB input hash
moved, so the payload fingerprint is now `4dca033fc2919a28d5df22883606e05a1a83ff4ec0f6f363e7bbaf4720a45c45`.
Pinned invariants unchanged (351/63/128; 16/31/31; stored-BET $8.57/$30.91).

Note: `gh pr merge 339 --auto --merge` is refused repo-wide ("Auto merge is not
allowed for this repository"), so the local-merge + immediate manual merge loop
remains the only path to landing PR #339 while main keeps advancing.
