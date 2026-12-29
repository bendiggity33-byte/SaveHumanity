# SESSION LOG — arena/e005aa3b-savehumanity (2026-12-29)

Task (directive "Kalshi github 4.0"): turn our ROI analysis into something
simple to understand, easy to reproduce, and able to rank the best signals by
ROI. Branch `arena/e005aa3b-savehumanity`, based on `8d8f4d23`.

## What was built

1. **Frozen methodology first** — `strategies_prereg/SH-E005AA3B-ROI-RANKING-v1.json`
   (+ `.sha256` sidecar, sha256 `fc421db567ac101e7b122b3940483483714ba5766402a7816b12eddfb13e371f`),
   written and hashed BEFORE any outcome join or ROI computation in this session.
   Freezes: settlement join (identical to v2: S1 Kalshi resolution > S3 main-DB
   final > S2 ESPN finals; seeds excluded; lookahead excluded everywhere),
   ladder replay (`confidence_tier_units` + `order_plan`), fee ASSUMPTION
   (0.07·p·(1−p)), ranking order (ROI% → net$ → id), group labels
   (n≥30 RANKED / 10–29 PROVISIONAL / <10 EXPLORATORY), outputs, DB hashes.

2. **`savehumanity/roi_ranking.py`** — read-only one-command pipeline.
   Verifies spec sidecar hash (refuses on tamper), hashes both committed DBs at
   run time (mismatch ⇒ hard failure; `--allow-different-db` logs a DEVIATION),
   settles all stored signals via the imported v2 resolver, replays the 1-unit
   ladder, and emits:
   - `reports/ROI_RANKINGS__e005aa3b.md` — plain-language report: TL;DR,
     30-second reading guide, headline (realized), top signals by realized ROI
     (deterministic, top 15 shown), per-ticker dedup sensitivity, group cut
     tables (decision/gates/category/strategy/side/price bucket) with Wilson
     95% win-rate intervals and labels, model-implied watchlist (labeled
     hypothesis) + §4b seed-excluded ADDITIONAL cut, reproduction section,
     honest limitations, column definitions.
   - `data/roi_rankings__e005aa3b.csv` — one row per settled ladder-bet signal
     (21 lines), full audit trail.
   - `data/roi_rankings__e005aa3b.json` — full payload incl. gross+net per
     signal, group stats, calibration inputs.

3. **`docs/ROI_ANALYSIS_SIMPLE.md`** — the "simple to understand" explainer:
   the five numbers, outcome-match provenance tiers, how a signal becomes an
   ROI number, how to rank best signals, byte-for-byte reproduction, honest
   limitations, FAQ (incl. why REJECT signals appear and why +18.19% must not
   be quoted as performance).

4. **Reproduction path** — `tools/reproduce_roi__e005aa3b.sh` (spec check →
   DB hashes → run → output hashes) and CI workflow
   `.github/workflows/roi-analysis__e005aa3b.yml` (spec tests + replay on push;
   uploads the 3 outputs; read-only; no secrets).

5. **Tests** — `tests/test_roi_ranking__e005aa3b.py` (17 tests, all passing):
   ROI math, group labels, buckets, ranking order/ties, dedup, summarize
   (incl. drawdown ordering), CSV round-trip, t-stat helper, committed-spec
   sidecar integrity, DB smoke test.

## Headline results (honest)

- 297 stored signals → **51 settled** (120 seed-excluded, 126 no-evidence,
  0 lookahead) across **14 distinct games / 27 tickers** (S1 51/51).
- All-settled ladder replay: **$+8.59 net on $47.22 cost = +18.19% ROI**
  (20 bets; t=0.55, p=0.59 — NOT significant). 1-contract baseline: −$1.33.
- **Stored-BET book (like-for-like with v2):** 10 bets, $+2.13 net on $23.70
  cost = **+9.01%**, matching `SETTLEMENT_REPLAY__sh5b82e809.md` exactly.
- Per-ticker dedup: $+4.07 on $25.71 (+15.84%) — direction holds, magnitude
  shrinks.
- Best realized signals (§2): signal 106 (KXNBAGAME-26DEC27OKCHOU-OKC, BET,
  8/10 gates, +239.9%) leads; winners cluster in low-price (0.29–0.39) YES
  moneyline legs. This is 14-game evidence, not an edge.
- REJECT-decision group (n=41, "RANKED" label by count): +$6.46 (+27.45%) —
  calibration evidence that gates blocked winners, but EXPLORATORY-grade
  evidence per game; no threshold changes made.
- Model-implied companion (§4) is dominated by seed clones under the frozen
  "ALL signals" rule; §4b (seed-excluded, ADDITIONAL/unfrozen) is the usable
  watchlist — top hypothesis: signal 81 (KXNBAGAME-26DEC25PHILAL-LAL).

## Determinism verification

Two consecutive runs with `SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)` produced
byte-identical outputs (sha256 a7b3ec3d… md, 78d6b614… csv, 27d2aef0… json).
CSV is stable across runs; `generated_at` is the only wall-clock field and is
pinnable via `SOURCE_DATE_EPOCH`.

## What was NOT done / flags

- No strategy, gate, or threshold changed; nothing promoted or retired.
- No demo order placed (no execution credentials used; analysis is read-only).
- Frozen spec covers the ranking method; §4b watchlist and the BET-book
  headline line are ADDITIONAL cuts, labeled as such (additive analysis was
  post-results; freezing them now would be dishonest).
- Pre-existing main-branch test failures unrelated to this session were noted
  (file_registry freshness, sh_5d218550 staking, sh_e7bad6cb artifact).
- Sandbox lacks pytest by default; installed with --break-system-packages
  (ephemeral, session-only). CI uses requirements.txt (pytest>=8).

## Continuity / next steps

- Re-run `tools/reproduce_roi__e005aa3b.sh` whenever resolutions land (target:
  ≥30 distinct settled games — then ROI can head a decision).
- v2 spec (separate freeze, after owner sign-off): freeze seed exclusion into
  the model-implied cut; consider REJECT-group counterfactual under the 75%
  gate rule with walk-forward halves.
- Audit `resolution_settlement.py` `_to_epoch` usage parity (queued by v2).

## Addendum — merged origin/main (live collect) + spec v1.1 (2026-12-29T06:25Z)

- origin/main moved under this branch: `365aa9a` (SH v4 cycle 2026-12-29T06:10:43Z,
  demo-only collect — rewrote `data/savehumanity.db` bytes dd56cf12… → 23fed693…)
  and `e348868` (price ticks). Both merged in cleanly except `file_registry.json`
  (count conflict; resolved to the union of both sides' entries, 2412 files,
  integration test green).
- DB row counts verified IDENTICAL (signals 297, trades 24, resolutions 4160,
  games 90, simulations 88); v1 re-run with `--allow-different-db` produced
  IDENTICAL results (51 settled / 14 games / +$8.59 on $47.22 = +18.19%; top
  signal 106). The byte change is content-neutral for this analysis.
- Spec **SH-E005AA3B-ROI-RANKING-v1.1** frozen (sha256 9accc4fe…): identical
  methodology, re-pinned DB. `--spec` flag added to the module; default is now
  v1.1; v1 remains valid for the pre-merge record (`--spec` …v1.json). Both
  sidecar hashes verified by tests.
- Outputs regenerated under v1.1 (SOURCE_DATE_EPOCH=1798525322): md 2b47ccd5…,
  json edb1a646…, csv 78d6b614… (unchanged). Consecutive runs byte-identical.
- Full test suite: **1588 passed** (was failing earlier only on missing sandbox
  deps; cryptography/requests/websockets installed session-locally).

## Addendum 2 — merge of PR #333 (parallel ROI ranker) + spec v1.2 (2026-12-29T06:40Z)

- origin/main moved under the branch repeatedly (live collects + PRs #327/#329/#333/#334).
  Merged twice. **Main (PR #333, arena/2d33ae93) independently shipped `savehumanity/roi_rank.py`**
  — a complementary 1-contract snapshot ranker (`data/roi_dataset/signals_snapshot.csv`,
  Bonferroni-controlled group-family ranking, `rank --check` drift mode, report
  `reports/ROI_RANKING.md`). Both deliverables kept, cross-linked in README / SESSION_NOTES /
  SUGGESTIONS / docs/ROI_ANALYSIS_SIMPLE.md. Numerical cross-check: flat-stake net −$1.33
  over 51 settled signals on both sides (ROI −5.2% on $25.55); stored-BET +$2.13 both.
- DB rewritten AGAIN by demo-only live cycles (bytes 23fed693… → a1294a6d…; row counts
  identical). Rather than bump the pin every cycle, the freeze semantics were extended
  (code change, unit-tested): specs may declare `invariant_table_counts`; byte churn with
  identical outcome-relevant counts is now a logged **soft DEVIATION** (proceed, report
  it), any count change remains a hard failure. **Spec v1.2** (`10e99e24…`) embodies this;
  v1/v1.1 keep strict byte-pin semantics. Methodology unchanged; outputs regenerated
  byte-identically in numbers (md ea6a3eb0…, csv 78d6b614… unchanged, json 2c032ef1…,
  SOURCE_DATE_EPOCH=1798526019).
- Full suite after all merges: **1690 passed** (before v1.2; re-verified after).

## Addendum 3 — v1.2 soft-DEVIATION verified on a fresh live-collect rewrite (2026-12-29T06:45Z)

- Another live collect rewrote the DB bytes again (→ c0039ddc…; row counts STILL identical
  297/24/4160/90/88). Running the v1.2 tool on the merged tree proceeds automatically and
  logs: "DEVIATION (soft, content-invariant): … invariant table counts match … methodology
  unchanged, results expected identical". Results identical (51 settled / +$8.59 / +18.19%).
- Committed outputs attest the current tree DB (md d9c1d909…, json b54ad26a…; csv 78d6b614…
  unchanged across all runs and spec versions). The soft-deviation note in the committed
  report is the tool working as designed, not an error.
- Remaining PR conflict risk after merge: only generated files (file_registry.json). Resolution
  is mechanical (`python -c "from savehumanity.ids import write_registry; write_registry('.')"`);
  SUPREME_MASTER_RESEARCH_LINKS.md regenerates via scripts/build_master_links.py.
