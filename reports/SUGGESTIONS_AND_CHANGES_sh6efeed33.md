# SUGGESTIONS & IMPROVEMENTS — sh6efeed33 (2026-12-29)

_Session-specific suggestions. The canonical generated log is `reports/SUGGESTIONS_AND_CHANGES.md`; this file adds the session's proposals, testing results and implemented changes. Proposals are never implemented behind the scenes; they are documented here as proposed hypotheses with expected-impact reasoning — see the frozen pre-registrations in `strategies_prereg/` before any live change._

## Implemented in this session

| ID | Change | Rationale | Status | Evidence |
|---|---|---|---|---|
| S1 | Tier-B ESPN player game logs -> `player_game_stats` (5 leagues, verified=0, namespaced ids, provenance re-hashed) | `player_game_stats` was empty: every props/parlay research surface (9-of-10, prop EV, calibration) was starved for ALL leagues | **implemented** | `savehumanity/espn_player_stats__sh6efeed33.py`; 7 offline tests (`tests/test_espn_player_stats_tierb__sh6efeed33.py`); wired into live ingest; fresh tournament run (243 signals) |
| S2 | `collectors.parse_summary_player_lines` carries team name from boxscore team blocks | needed to label Tier-B player rows without guessing | **implemented** | existing mock fixtures + 1 new test |
| S3 | Gate tournament regenerated on the repaired store (243 signals) | rankings must reflect the post-repair DB | **implemented** | `reports/STRATEGY_LEADERBOARD__sh6efeed33.md` + `data/strategy_leaderboard__sh6efeed33.json` |

## Proposed next (owner decisions or gated on data)

| ID | Change | Rationale | Gate/impact |
|---|---|---|---|
| P1 | Verify real boxscore parsing in first live cycle (team resolution, namespacing spot-check) | offline tests prove storage semantics, not payload compatibility; an owner VERIFY before calibration consumes these rows | first `live` cycle from Actions; do not consume in calibration before sign-off |
| P2 | Wire Tier-B player rows into the calibration harness (research-only, labeled `espn_game_summary_tierb`) | n=0 official finals; Tier-B measured PTS is currently unusable evidence | calibration report after P1 sign-off; never order/settle from Tier-B |
| P3 | `last10_over_counts` for props from Tier-B rows | 9-of-10 synthetic until verified finals land | needs verified official finals (official NBA path) OR owner-approved Tier-B-labeled research surface |
| P4 | Re-rank tournament on realized ROI once settled_n > 0 | current ranking is model-implied only; the v2 slate book may settle in days | needs owner settlement-flag decision + Kalshi results; update leaderboard artifact |
| P5 | Run the canonical `gate_tournament` + walk-forward STABLE sanity check over the full sweep at 1,543-test coverage | cheap re-check after the DB drifted to 243 signals | smoke-verified (winner family unchanged: k9/prov+risk family) |
| P6 | Estimator-C slope + fatigue constants fit on verified finals | current 3.0 slope + fatigue constants are VERIFY flags | needs official NBA provenance (blocked: stats.nba.com unreachable from Actions) |
| P7 | Owner decision: `settle_from_kalshi_resolutions` flag | dry-run planner is ready; slate trades can't settle otherwise | owner decision pending (Issue #97 family) |
| P8 | Owner decision: workflow consolidation (79 files) | v4 canonical is the proposed single replacement | owner action; do NOT mass-delete |
| P9 | Owner decision: `ESPN-<sport>-<event>` games with date-fallback ids have no boxscore join | ~50% of Tier-B final games may be unreachable this cycle (no real event id) | improve `parse_espn_scoreboard_games` to emit a real event id whenever ESPN provides one; verify |

## Rejected this session (with reasons, so they are not re-tried blindly)
- **"Trust the top sweep config (`k9|prov+risk`, 10 bets, 123.5% model ROI) as the emitting config"** — REJECTED as a policy move. It drops the disagreement cap and px floor; model-implied only; settled_n=0. The emitting guards (k>=8 + hard + EV>=0.03 + dis<=0.15 + px>=0.10) already correctly block incident-era signals; changing guards would re-readmit them. Documented in `reports/STRATEGY_LEADERBOARD__sh6efeed33.md` §Current emitting configuration.
- **"Backfill Tier-B player rows into settlement"** — REJECTED. `player_game_stats` rows must stay verified=0; settlement requires games.verified=1 AND player_game_stats.verified=1 (settlement.py). Tier-B cannot settle, period.
- **"Dispatch a `live` cycle from this branch to force demo-order placement"** — REJECTED for this session. The v4 scheduled cycles on main already run collect every 15 min; placing new demo orders requires the incident-era gates to re-verify the open #182 window, and my branch's scope is verified read-only + code. Offline proof covers the path; live proof is owner-controlled.

## Open questions
- Does the live 10-gate emitting config guard-rail hold at 243 signals (8 bets)?
  YES — settled_n=0; the emitting block (k>=8/10 hard provenance+risk limits, EV>=0.03, dis<=0.15, px>=0.10) replays to 8 bets on $46.62, 28.0% model-implied ROI, STABLE. Ablation unlocks 0 extra at emitting thresholds (blocking constraint is joint). Re-verify each cycle.
- Did the v4 `live` mode (daily 12:00 UTC) fire this cycle? YES-ish — main's last run was 02:29:54Z (collect). Per-branch live runs require owner action (P1).
- Are the 7 new Tier-B tests enough? YES for storage semantics, pipeline wiring and parser shape. NOT for live ESPN payload compatibility (P1).
