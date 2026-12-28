# SESSION_LOG__sh_e2ac4cdc — arena/e2ac4cdc-savehumanity ("Kalshi github 4.0", 2026-12-28)

Branch `arena/e2ac4cdc-savehumanity` from `ad88931` (main).

## Baseline (verified before edits)
- Full suite in a venv (`pip install -r requirements.txt`): all tests pass, 0 failures.
- Sandbox egress: `external-api.demo.kalshi.co` unreachable (HTTP 000); `api.github.com` reachable.
  Live Kalshi demo collection and order work therefore run only in GitHub Actions (repo secrets).
- Canonical DB (read-only): trades 10 (2 closed, 8 resting), signals 193, validation_gates 1930.

## Gap identified
The directive requires a permanent strategy leaderboard (ROI, win rate, EV, significance, drawdown,
risk-reward, performance by gate count and category). Docs mention it; no code computed it.
No open issue claims this scope (open claims cover gate ablation, dashboards, trade analysis, settlement bridge).

## Change
1. `savehumanity/leaderboard.py` — read-only (`mode=ro`) leaderboard over demo `trades` joined to
   `validation_gates`. Settled-only ROI; RANKED needs >=30 settled, else PROVISIONAL (sorted last);
   one-sample t-stat; max drawdown; risk:reward; by strategy, gate count, category, strategy x gates.
   Append-only history keyed by trade-set SHA-256 (no duplicate snapshots).
2. `tests/test_leaderboard__sh_e2ac4cdc.py` — 11 tests: hand-computed metrics, resting exclusion,
   non-demo exclusion, provisional sorting, gate breakdown, hash stability, read-only enforcement,
   idempotent history, empty DB, live-DB smoke (asserts the DB mtime is unchanged).
3. `docs/STRATEGY_LEADERBOARD.md` — usage, rules, outputs.
4. Generated: `reports/STRATEGY_LEADERBOARD.md`, `reports/strategy_leaderboard.json`,
   `data/strategy_leaderboard_history.jsonl` (first snapshot).
5. `file_registry.json` regenerated via `savehumanity.ids.write_registry` (0 collisions).

## Verification
- Leaderboard numbers reconcile with the existing session analysis: PnL -$0.59, ROI -12.2%, staked $4.84.
- Full suite after changes: all pass.

## Findings
- Current demo book: 1 strategy (SH-STRAT-005-market-slate-neutral-fullgame-v1), n_settled=2 → PROVISIONAL.
  No strategy can be ranked, promoted, or retired on this data. This is recorded, not hidden.
- 8 resting trades are past their game date (see TRADE_ANALYSIS report). They remain exposure
  until a verified settlement; the leaderboard does not guess their outcomes.

## Flagged for review
- Sandbox cannot reach the Kalshi demo host, so no new demo orders, prices, or settlements were
  collected this session. Collection stays with the Actions workflows.
- The leaderboard is not yet wired into a scheduled workflow. Wiring needs a workflow change, which
  the coordination rules put behind review; the command is documented in docs/STRATEGY_LEADERBOARD.md.
- Ledger-book settlements (12, +$3.46) are a separate book and are intentionally not blended in.
