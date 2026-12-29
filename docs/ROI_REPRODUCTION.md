# ROI — how to reproduce and rank signals by ROI

Session arena/eab5d488-savehumanity ("Kalshi github 4.0"). This is the
walkthrough for the *simple* ROI analysis. The deep-dive versions remain
`reports/STRATEGY_LEADERBOARD.md` (demo book by strategy/gate/category) and
`reports/RANKINGS.md` (signal EV ranking); this page is the one to read first
and the one to trust for reproducibility.

## The 60-second mental model

A Kalshi YES contract costs `p` USD and pays `$1` if YES happens, `$0`
otherwise. `NO` is the mirror image. Therefore:

```
PnL per contract = (side == resolution ? 1 : 0) − p − fee
ROI per contract = PnL / p            (stake-independent)
fee ≈ 0.07 · p · (1−p)                (Kalshi taker, unrounded approximation)
```

Buy YES at 39¢ and YES happens → `(1 − 0.39 − 0.017)/0.39 ≈ +152%`.
Buy YES at 39¢ and it does not → `(0 − 0.39 − 0.017)/0.39 ≈ −104%`.
Ranking by ROI is ranking by exactly this number, worst case included.

## What you get

| File | What it is |
|---|---|
| `reports/ROI_SIMPLE.md` | The human report: 60-second explainer, worked example, Lens A & B tables, rollups by strategy / gates / category / decision, limitations. |
| `reports/roi_summary.json` | The same content machine-readable: full per-signal rows with rank, rollups, input fingerprint. |
| `savehumanity/roi.py` | The generator. Stdlib-only, read-only DB access. |
| `tests/test_roi__eab5d488.py` | Fixture-DB tests for the maths, the ranking, the exclusions and byte-level determinism. |

## Two lenses, never blended

- **Lens A — actual Kalshi DEMO trades.** `trades.source='kalshi_demo'`,
  settled/closed with a recorded `pnl_usd` only. Resting/open orders are
  exposure, not results. This is the only lens that reflects real (demo)
  money. Currently n=2 settled → PROVISIONAL; the 30-trade RANKED bar is in
  `savehumanity/leaderboard.py` (`MIN_RANKED_N`).
- **Lens B — signal replay (counterfactual).** Every row in `signals` whose
  ticker joins to `market_resolutions` (verified YES/NO) is replayed as one
  contract bought at the recorded `price_usd`, held to settlement. This is
  not the demo book and must never be described as such — it answers
  "which signals were right, and by how much?" against verified outcomes.
  REJECT signals are included on purpose; excluding them would be
  survivorship bias. Use §3b of the report (BET-only) for the actionable cut.

## Reproduce it exactly

From a clean checkout of this branch (the database `data/savehumanity.db` is
tracked in git on purpose):

```bash
pip install -r requirements.txt   # only for running the test-suite; the report itself needs stdlib only
python -m savehumanity.roi        # writes reports/ROI_SIMPLE.md and reports/roi_summary.json
```

Expected fingerprint for the current committed DB:

```
input_sha256: c7c021577872b8603ab83f2f13b8551d948a6e9d818dc69df5f1b515d39c0871
replay_signals: 51   lens_a_settled: 2
```

`input_sha256` is a SHA-256 over every field of `signals` (joined to
`market_resolutions`, with per-signal gate pass counts) and of demo `trades`
that the report uses — `id`, ticker, strategy, side, price, EV, units,
decision, result, category, gates, contracts, status, pnl, settled_at-class
fields. It does **not** depend on wall-clock time, file paths, or dict
ordering. If two runs print the same fingerprint, they used identical inputs.

### Byte-identical reruns

`generated_at` defaults to now (UTC). Override it to make the markdown
byte-identical across runs:

```bash
python -m savehumanity.roi --generated-at 2026-12-29T00:00:00Z
git diff --stat reports/ROI_SIMPLE.md   # no metrics move; only the timestamp line can
```

### Verify the maths by hand (30 seconds)

1. Pick signal #106 in `reports/roi_summary.json` (`replay.rows`).
2. In the DB: `SELECT price_usd FROM signals WHERE id=106;` → `0.29`;
   `SELECT result FROM market_resolutions WHERE ticker='KXNBAGAME-26DEC27OKCHOU-OKC';` → `yes`.
3. `fee = 0.07 × 0.29 × 0.71 = 0.0144`; `pnl = 1 − 0.29 − 0.0144 = 0.6956`;
   `roi = 0.6956 / 0.29 = +239.9%`. Matches the report.

### Refresh after new settlements land

When the live cycle settles more markets, `market_resolutions` grows and the
same command simply emits a larger Lens B — no code changes:

```bash
python -m savehumanity.roi && git diff reports/ROI_SIMPLE.md reports/roi_summary.json
```

Commit the regenerated reports alongside whatever ingestion produced the new
resolutions. The pre-registration rules are unchanged: nothing in this report
promotes or retires a strategy; that decision remains gated on n ≥ 30 settled
trades plus the validation-gate programme in `docs/02_validation_gates.md`.

### Tests

```bash
python -m pytest tests/test_roi__eab5d488.py -q     # 8 tests, fixture DB, no network
```

Covers: contract PnL math (yes/no, win/loss), demo-book source filtering,
ROI ranking order, exclusions (unresolved tickers, price ≤ 0), gate-bucket
ordering, fingerprint stability/sensitivity, byte-identical reruns.

## Reading the rankings without fooling yourself

1. **ROI is longshot-biased.** A 2¢ YES that wins is +4800% ROI and a
   −100% chance of losing 2¢. Sort by ROI to see capital efficiency per
   dollar, not to pick trades. Cross-check the `EV claimed $/ctr` column:
   signal #1 (#106) claimed +$0.12 EV and paid; signals at the top of §3a
   that claimed negative EV (e.g. #92 at $+0.009) are the model disagreeing
   with itself, not edge.
2. **BET vs REJECT gap.** If BET signals did not out-ROI REJECT signals, the
   gates added nothing. Currently: BET +10.8% mean ROI vs REJECT −12.9% on
   Lens B — directionally right, tiny n, wildly noisy (median BET ROI is
   −104%: one big winner carries the mean). Treat as a hint, not a verdict.
3. **Gates monotonicity.** §4b shows mean ROI by gates-passed bucket: 9/10
   (+30.3%) and 8/10 (+16.7%) beat 7/10 (−35.2%) and 10/10 (n=1, −104%).
   Encouraging but n=1 at 10/10 and everything < 30 ⇒ PROVISIONAL.
4. **Coverage collapse.** Only NBA full-game markets currently have both
   signals and resolutions. Weather/crypto/economics/politics slots in
   automatically once `market_resolutions` covers their tickers — the code
   does not special-case NBA.

## Known limitations (see `reports/ROI_SIMPLE.md` §6 for the live list)

- Lens B is hold-to-settlement; exits and partial fills are ignored.
- Fees are the unrounded 7% approximation (cent-level rounding could flip an
  EV penny, never an ROI rank at this n).
- Units are not normalized to dollars; ROI is per contract by design.
- `market_resolutions` proves the outcome, not that any order filled —
  Lens A is the only actual-money lens.
- All resolved signals today are one strategy (`SH-STRAT-005-market-slate-neutral-fullgame-v1`) in one
  category (NBA). Generalization awaits settlement coverage of the other
  categories.
