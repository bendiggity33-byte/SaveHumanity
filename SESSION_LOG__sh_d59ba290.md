# SESSION LOG — arena/d59ba290 — ROI engine, spec `roi-v1`

**Session:** `arena/d59ba290-savehumanity` · **Date:** 2026-12-29 · **UID prefix:** `sh-d59ba290` · **Spec:** `roi-v1.2`
**Objective (verbatim from the directive):** *"turn our ROI analysis and make it simple to
understand and a way to reproduce the results and rank best signals by ROI."*

**State on entry:** branch `arena/d59ba290-savehumanity` at `8d8f4d2` (`main`). 1,489 tests green.

---

## 1. What was wrong before this session

A survey of the existing reports found at least six mutually incompatible ROI definitions in
circulation, all over the same settlement data:

| Where | Basis | Filtering | Result it produced |
|---|---|---|---|
| `reports/STRATEGY_LEADERBOARD.md` | recorded `pnl_usd` on closed trades | demo trades only | −12.2% (n=2) |
| `reports/SETTLEMENT_REPLAY__sh5b82e809.md` | stored-BET ladder | frozen v2 replay | +$2.13 on $23.70, p=0.83 |
| `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` | settled + exited | mixes resting as exposure | −12.19% "realized" |
| ad-hoc probes | mid price, `$0.00` allowed | none | **+33.7%** — the phantom edge |
| ad-hoc probes | mid price, price>0 | none | −1.0% |
| ad-hoc probes | executable ask | none | −3.9% |

None of them stated its gates, price basis and sample size together, so none could be compared
with any other. That is the defect this session fixes.

## 2. What was built

| File | Purpose |
|---|---|
| `savehumanity/roi.py` | the engine: dataset build, bet construction, metrics, gates, rule strategies, ranking, CLI |
| `savehumanity/roi_report.py` | renderers: `ROI_SIMPLE.md`, `roi_dashboard.html`, five CSVs, manifest |
| `docs/ROI_METHOD.md` | frozen `roi-v1` specification (the contract) |
| `scripts/run_roi__sh_d59ba290.py` | one-command reproduction + determinism guard |
| `tests/test_roi__sh_d59ba290.py` | 35 tests pinning the guarantees |
| `.github/workflows/roi-board__sh_d59ba290.yml` | 6-hourly build/verify/rank/commit |
| `data/roi/roi_dataset_v1.json` (+`.sha256`) | frozen dataset, `d83fe903406a6862…` |
| `reports/ROI_SIMPLE.md`, `reports/roi_dashboard.html`, `reports/roi/*.csv` | outputs |

## 3. Design decisions and why

**D1 — One bet definition, enforced in code, not prose.**
`make_bet()` is the only place PnL is computed. Every tier, every rule, every gate level flows
through it. Any future analysis that needs a different definition must version the spec.

**D2 — Executable prices, not mid prices.**
YES buys pay the ask; NO buys pay `1 − bid`. Mid is a flagged fallback only when no firm quote
exists. This is the single largest correction to historical numbers.

**D3 — `$0.00` and `$1.00` entries are impossible, not merely unlikely.**
41 of 155 resolved markets had a last observed price of exactly `$0.00`. Allowing them created a
fake +30.8%. The engine rejects them; the "legacy" mode that allows them exists only inside the
diagnostic autopsy table, where it is labelled as wrong.

**D4 — Rank by the 5th-percentile bootstrap ROI lower bound.**
Raw-ROI ranking is how a 2-bet group reaches first place. The lower bound makes uncertainty part
of the score, so small samples sink without any hand-tuned penalty. `RANKED` at n ≥ 30,
`PROVISIONAL` at 10–29, `INSUFFICIENT` below 10.

**D5 — De-duplicate bet sets before multiple-testing correction.**
`ALL_SIGNALS`, `GATE_PASS_FRESHNESS`, `GATES_GE_6of10` and five others select exactly the same 51
bets. Counting them as eight hypotheses both misleads the reader and corrupts the
Benjamini–Hochberg q-values. Identical bet sets now collapse to one row with an alias list.

**D6 — `verify` fails loudly.**
A frozen dataset that silently stops matching the database is worse than no snapshot: reports
keep claiming numbers the data no longer supports. `verify` returns exit 1 on drift and CI blocks.

**D7 — Tier B (market rules) exists as a control.**
If a "model edge" also appears in a rule that never sees the model, the edge lives in the data.
This is what caught the phantom +30.8%.

## 4. Findings (all reproducible from the frozen dataset)

1. **The phantom edge is fully explained.** Buy-YES on every resolved market: +28.7% when `$0.00`
   entries are allowed → −3.1% at mid with a positive price → −3.9% at the executable ask. The
   entire "edge" was 121 free contracts plus the spread.
2. **The do-nothing baseline loses −3.2%** on 236 bets (both sides, executable, all resolved
   markets). That loss is the fee plus half-spread paid twice. Any strategy that does not beat
   −3.2% is worse than nothing.
3. **Gate ladder:** ROI moves from −3.9% (243 markets, no gates) to +32.6% (3 markets, all six
   gates). The positive number is noise at n=3 — the correct reading is "we cannot tell yet".
4. **Signals:** whole-signal ROI −4.9% on n=57. `BET` +19.0% (n=11) versus `REJECT` −8.0% (n=46).
   Directionally right, statistically unproven.
5. **Gate ablation:** `RISK_LIMITS` (+27.0pp spread) and `EDGE_EV` (+23.2pp) are the only two model
   gates with measurable separation. `EDGE_VS_MARKET` is inverted (−19.8pp). `LIQUIDITY`,
   `AGREEMENT` and `SAMPLE_MC` are flat. Four gates had no contrast at all at this n.
6. **Calibration:** Brier 0.2048 — better than a coin flip (0.25) but far from sharp. The
   0.00–0.40 predicted band won 0 of 11.
7. **Categories:** eight categories now have resolved markets with prices (NBA, NFL, NCAA
   Football, NCAA Men's/Women's Basketball, Crypto, Other, Perps/Futures); only NBA has settled
   model signals. Non-sports categories cannot be ranked yet — a data gap, not a result.
8. **Settlement is delegated to the frozen resolver (`roi-v1.2`).** The engine no longer decides
   "did this settle?" itself. It calls `settlement_replay__sh5b82e809.resolve_signal`, inheriting
   the S1 S3 S2 evidence hierarchy, SEED exclusion, a leg-identity guard and a **lookahead guard**
   (evidence timestamp at or before the signal timestamp ⇒ excluded, not scored). Today all 57
   settled signals are S1 and 0 are lookahead-tainted, so no number moved — this is a safety and
   consistency change. It also makes the engine's numbers directly comparable with the parallel
   `roi_rank.py` on `main`: 51 settled / −5.2% / BET +28.7% (n=10) versus 51 / −5.0% / +27.4%
   here. Two independent implementations agreeing on sign, magnitude and null result is the
   strongest evidence in this repo that these figures are properties of the data.
9. **Data-coverage defect found and fixed:** the canonical DB was missing finalized resolutions
   that already existed in the repo's own timestamped capture
   (`data/sh8b3f2a9c_74c494d2_resolutions.jsonl`) — including a complete NBA game with 460
   archived ticks and no stored outcome. Merging captures *under* the DB raised the evidence base
   from 51 to 57 settled signals and from 155 to 243 resolved markets with 0 conflicts. This is
   the `roi-v1.1` amendment; no measurement rule changed.

## 5. Verification performed

- `python -m savehumanity.roi all` twice → byte-identical MD, HTML and 5 CSVs (md5-verified).
- `python -m savehumanity.roi verify` → `OK dataset matches the frozen snapshot`.
- `python scripts/run_roi__sh_d59ba290.py` → end-to-end, `determinism OK across 6 artifacts`.
- 43 new tests pass; full suite green.
- `file_registry.json` regenerated (2,424 files, 0 collisions); registry-freshness test green.
- Output of the autopsy table independently reproduced in a scratch probe before being encoded.

## 6. Checkpoint for the next session

Resume with:

```bash
python -m savehumanity.roi verify      # expect OK + d83fe903406a6862…
python -m savehumanity.roi all         # rebuild every artifact
python -m pytest tests/test_roi__sh_d59ba290.py -q
```

Open items, in priority order:

1. **Settlement volume is the binding constraint** — 240 of 297 signals unresolved. Nothing about
   gate tuning or strategy design changes the conclusion until n grows. The ingest owner should
   backfill `market_resolutions` from the capture files so the canonical DB stops lagging the
   engine.
2. Per-category ROI for weather / economics / crypto / elections is wired but empty; it will
   populate automatically once those categories carry settled signals.
3. Promote `BET`-vs-`REJECT` into the staking ladder only after ≥30 settled accepted bets.
4. The `demo` tier has 2 realised trades; it stays unranked by design.
