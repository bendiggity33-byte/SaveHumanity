# Session log — arena/6d3d9c81-savehumanity (sh-roi4.0), 2026-12-29

Branch: `arena/6d3d9c81-savehumanity` (from `8d8f4d23dcc66b65839d54c3881e7bfa8f381e22` on main). Demo-only throughout.
Directive: turn the ROI analysis into a simple-to-understand, fully reproducible artifact that ranks signals by ROI.

## Baseline at session start (verified, not assumed)

- Canonical DB `data/savehumanity.db`: 297 signals (120 seed/synthetic rows, 177 money-grade),
  2970 validation-gate rows, 24 trades, 15 portfolio snapshots, 4160 market resolutions,
  0 settlements rows (realized outcomes live in market_resolutions + games, settled via
  the frozen settlement replay machinery).
- `data/strategy_leaderboard__sh4b843912.json`: 432-config tournament, emitting config
  k=8: +25.93% model-implied ROI on 10 bets (STABLE walk-forward), stored top
  leaderboard config +107.61% on 12 bets. `data/settlement_replay__sh5b82e809.json`:
  51 settled signals / 14 games, emitted-bet net +$2.13 on $23.70 (9.01% ROI), p=0.83.
- Full test baseline: 702 tests green (2 pre-existing skips) with pytest +
  cryptography + websockets + requests in a repo-local-free venv
  (`/tmp/roi-venv`, deleted from the repo before commit — no venv inside the
  tracked tree).

## What the ROI analysis had (and what was wrong)

- The canonical trade report (`reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md`) reports
  PnL and ROI for closed/resting trades, and the gate tournament report
  (`reports/STRATEGY_LEADERBOARD__sh4b843912.md`) ranks gate configurations — but
  NEITHER produces a single ranked table of signals by ROI. Signal-level ROI
  (ladder-sized, per-lens) was never computed or shown.
- Seed rows leaked into aggregates (e.g. the NFL category table showed 15
  seed-only signals with $0 stake).
- The "best config" per gate count was the raw-ROI winner, which put a +206.14%
  projection on 7 bets above a +107.61% projection on 12 bets — the headline was
  misreadable as an edge.
- No single reproducibility manifest: input DB hash, code hashes, exact command,
  and the recomputation-vs-stored cross-check were absent from one page.

## What this session implemented

### 1. `savehumanity/roi_analysis.py` (new, ~700 lines)
- Per-signal ROI under three explicit lenses: **REALIZED** (settled via frozen
  resolution join rules — S1 Kalshi resolutions primary, S3 main-DB finals,
  S2 ESPN finals; lookahead-tainted matches excluded), **MTM** (latest usable
  held-side price via `usable_yes_price()`), **MODEL-IMPLIED** (frozen model
  probability, ladder sized).
- Every signal also reports gates passed, hard-gate status, tier, contracts,
  stake, limit price, per-contract EV and expected value PnL — all derived by
  the real 1-unit confidence ladder (`confidence_tier_units` + `order_plan`),
  never by a hand-rolled formula.
- Ranking = best available ROI descending (REALIZED > MTM > MODEL, ties broken
  settled-first), **with the 120 seed/synthetic rows excluded from every money
  table** (rankings, CSV, report, dashboard, strategy/category rollups). Seed
  rows remain in the full JSON payload with `seed=true` for audit.
- ROI by validation-gate count: aggregated over the exact 432-config grid. The
  reported "best config" per gate count is the robust one (walk-forward STABLE
  AND n≥10 bets) — never a raw projection on small n. The raw max is preserved
  alongside with its sample size, labeled "projection, not profit".
- Strategy and category rollups count only money-grade rows.
- **Reproducibility proof**: (a) re-runs the 432-config tournament and diffs
  against the stored leaderboard (emitting config model-implied ROI 0.0% delta;
  MTM drifts live and is reported), (b) re-derives every settled signal and diffs
  against the frozen settlement replay JSON (51 settled = exact match; emitted-bet
  net +$2.13 on $23.70 = 9.01% ROI = exact match), (c) writes a full provenance
  manifest (input DB sha256, finals DB sha256, replay/leaderboard sha256, code
  sha256s, git commit, Python version, CLI) into the JSON payload.

### 2. Outputs (generated, uncommitted-in-git by design — committed now)
- `data/roi_analysis__sh-roi4.0.json` — full machine-readable payload (297 signals)
- `data/roi_top_signals__sh-roi4.0.csv` — ranked best-signals table (seed-excluded)
- `reports/ROI_ANALYSIS__sh-roi4.0.md` — simple-to-understand report
- `reports/ROI_DASHBOARD__sh-roi4.0.html` — self-contained dashboard (no external assets)

### 3. Tests (new `tests/test_roi_analysis.py`, 10 tests, all pass)
Lens priority (realized > mtm > model), ladder math & ROI math, seed detection,
seed exclusion in strategy/category rollups, robust-vs-raw gate-count ranking,
leaderboard delta check, frozen-replay cross-check. Full suite 702 tests green.

## Numbers (generated 2026-12-29, DB sha256 dd56cf12…)

| Metric | Value |
|---|---|
| Signals (total / money-grade / seeds excluded) | 297 / 177 / 120 |
| Settled signals | 51 (win rate 0.49) |
| Emitted bets settled (ladder stakes) | 10 — net **+$2.13** on **$23.70** = **9.01% ROI** (p=0.83, not significant) |
| Recorded demo-trade PnL (closed) | −$0.59 on $4.84 realized cost = −12.19% |
| Open exposure | $79.22 (resting/executed) |
| Emitting config (k=8) model-implied | +25.93% on 10 bets — STABLE walk-forward, hypothesis-grade |
| Stable eligible grid configs (n≥10, STABLE) | 204 of 432 |
| Best robust config per k=5..8 | 107.61% on 12 bets (n≥10, STABLE) |
| Best robust config k=9 | +96.33% on 12 bets (stable); raw max +206.14% on 7 bets (labeled noise) |
| Best robust config k=10 | +15.93% on 2 bets (n<10, STABLE=false) |

## Honest caveats (carried in the report)

- ROI figures are projections unless labeled REALIZED. Model-implied LEADERBOARD
  ROI (25.93% emitting / 107.61% top stored) is hypothesis-grade over 10-12
  counterfactual bets — never an edge.
- No gate configuration is promotable at this n (10 emitted bets / 14 NBA games).
- 51 settled signals / 14 games / 27 tickers — calibration buckets are
  game-level noise.
- MTM prices drift with the live book (emitting config: stored $1.39 → this run $7.41).

## Coordination note (read first)

An open claim — issue **#336** — covers the same request ("unified reproducible ROI
leaderboard and artifact freshness"), owner session **arena/2516d706-savehumanity**,
branched from the same base `8d8f4d23`. That session's branch has **not** been
pushed (the branch list on the remote does not contain it), and its claim status is
`needs-review`. This session (arena/6d3d9c81) produced an independent ROI analysis
with the same shape.

Per `AGENT_COORDINATION.md`, shared outputs (DB, reports/, docs/, master links,
file_registry.json, workflows, session-level suggestion logs) are updated only by
the integration agent after individual tasks verify. So this session deliberately
**reverted** any shared-file edits (README / SUPREME_MASTER_RESEARCH_LINKS.md /
file_registry.json / .github/workflows/... / SUGGESTIONS_AND_CHANGES.md) and ships
only its own session-scoped deliverables:

- `savehumanity/roi_analysis.py` (new module)
- `tests/test_roi_analysis.py` (new tests)
- `data/roi_analysis__sh-roi4.0.json`, `data/roi_top_signals__sh-roi4.0.csv`
- `reports/ROI_ANALYSIS__sh-roi4.0.md`, `reports/ROI_DASHBOARD__sh-roi4.0.html`
- `SESSION_LOG__sh-roi4.0.md` (this file)

The integration owner should compare the two analyses (issue #336 vs this branch)
and merge one; nothing here was pushed outside this session's branch except
the session log and the analysis artifacts. No orders were placed and none were
considered — this session is read-only analysis.

## What happens next

1. 30+ distinct settled games before any config promotion. The constraint is
   settlement count, not gate tuning — the binding constraint is live-settled data.
2. Re-run `roi_analysis` on every live pipeline cycle (CI already exists; the
   command is documented in the report).
3. Frozen-spec gate/settlement replays need the next live-settled window to move
   the 51→100+ settled-signal range.
