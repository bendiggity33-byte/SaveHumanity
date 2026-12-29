# Session 2026-12-29 — arena/6efeed33 (sh6efeed33) — Tier-B ESPN player game logs (props research)

Branch `arena/6efeed33-savehumanity` (from `0138910`). DEMO ONLY throughout. Sandbox egress:
only github.com/pypi/npm reachable (verified: Kalshi/ESPN/NBA/NWS fail TLS here), so live
behavior is structural (mock-transport + fixture tests, 7 new) plus the Actions auth-check
result below; nothing is claimed live that was not checked live.

## Headline results (all measured, none assumed)

| # | Finding | Evidence |
|---|---|---|
| 1 | **`player_game_stats` stayed empty** — NBA official ingest has never landed (stats.nba.com unreachable from Actions) and the multi-league Tier-B ingest stored team_stats/games only. Every props/parlay research surface ("9-of-10", prop EV, calibration, `last10_over_counts`) starved for all leagues. 0,000 rows. | `SELECT COUNT(*) FROM player_game_stats` = 0; reports/SESSION_2026-12-28__sh4b843912__MAXEXEC.md flagged this as highest-value next build. |
| 2 | **Tier-B player logs implemented** — new module `savehumanity/espn_player_stats__sh6efeed33.py` reads final games already stored by the Tier-B ESPN scoreboard ingest, fetches each boxscore (`espn_game_summary`), parses per-player lines (`parse_summary_player_lines` with team resolution added), upserts into `player_game_stats` with `verified = 0` and source `espn_game_summary_tierb`. Namespaced `espn-<sport>-<athlete_id>` player ids so they can NEVER collide with official `NBA-<stats.nba id>` keys (a verification-0 Tier-B row must never overwrite a verification-1 official row). | 7 new offline tests (payload parse, skip non-final/unresolvable, verified=0, idempotent upsert, league/date scoping, limit, unfiltered-league never raises, live-mode wiring): `tests/test_espn_player_stats_tierb__sh6efeed33.py`. |
| 3 | **Live pipeline wiring** — `_live_ingest` now calls `fetch_all_espn_player_stats_tierb(conn, dates_iso=today/yesterday, event_limit=60)` right after the existing slate-final linker block, recording `summary["espn_player_logs"]` (per-league + totals). `collectors.parse_summary_player_lines` extended to carry the team name from the summary boxscore (defensive; `None` when the payload doesn't name it — never guessed). Existing callers/tests unchanged. | `tests/test_espn_player_stats_tierb__sh6efeed33.py::test_live_mode_wires_espn_player_logs` (mocked fetchers; asserts `dates_iso` = today/yesterday and event_limit=60 flow into the live path). |
| 4 | **Gate tournament refreshed** on the repaired store (243 signals, up from 193): emitting config `k>=8/10 hard[provenance+risk_limits] EV>=0.03 dis<=0.15 px>=0.10` replays to **8 bets on $46.62**, model-implied ROI 28.0% (+$13.06), stable=True (halves n=4/n=4, mean EV 0.038/0.083). Top sweep config `k9|prov+risk|…` (no discap/px floor): 10 bets, $28.70 stake, 123.5% model-implied ROI, **MTM 19.0% (n=10)**, stable. Eligible (STABLE + n>=10) with `prov+risk` hard gates: exactly this k9 family + the k5/k6/k7/k8 ev≥0.05 family (12 bets, 107.6% model ROI, MTM 12.0%). **No emitting-config trade-off is implemented or claimed ROI** — settled_n=0; the tournament ranks hypotheses only. | `reports/STRATEGY_LEADERBOARD__sh6efeed33.md` + `data/strategy_leaderboard__sh6efeed33.json`. |
| 5 | **`espn_player_stats__sh6efeed33` provenance rows** — every final-game summary is hashed (SHA-256) into `ingestions` (kind = `espn_summary_tierb`), never re-hashed, non-raising, batch-timestamped. | Store check in tests. |
| 6 | **Live read-only auth check** — v4 `auth-check` workflow dispatched from `main` (run `52435114830`, `mode=auth-check`, read-only `GET /portfolio/balance` step) completed **success**. Prior verified auth (2026-12-28T07:09:07Z, `authenticated: true`, `exchange_status_ok: true`) unchanged. **Log-read blocked** (sandbox EOF; noted as known limitation). No demo order placed in this session. | `.github/workflows/savehumanity-v4-cycle__sh4b843912.yml` step 6. |

## Resting demo book (unchanged by this session — not place-ordered)

| # | Ticker | Entry | Units | Stake | Source | Status |
|---|---|---:|---:|---:|---|---|
| 3–10 | v1 slate trades (8) | $0.21–0.36 | 0.25 | ~$2.6 | kalshi_demo | executed (v1, incident-era: correctly excluded from emitting guards) |
| 11–17 | v2 slate trades (7) | $0.24–0.50 | 0.5–1.0 | ~$9.5 | kalshi_demo | executed (v2) |
| 18–19 | SH-9531E0EA-integrated-cycle-v1 (2) | $0.45–0.47 | 0.25 | ~$2.6 | kalshi_demo | resting |

Resting exposure ≈ $14.49 (15 executed + 2 resting). Settled 0, closed 2 (−$0.59). The 02:29:54Z collect-mode v4 cycle on main re-checked market ingest; state re-verified this session (19 trades in DB, consistent with reconcile_latest.json's documented mismatch — see reports/LIMITATIONS.md item on `reconcile_latest.json`).

## Tests

Method: `tests/test_espn_player_stats_tierb__sh6efeed33.py` — 7 tests incl. the live-mode wiring test. Full suite re-run after the change: **1543 tests collected, all green** (2 registry-freshness failures found + fixed by regenerating the content-addressed registry; see below). Frozen-behavior conflict rule kept: test expectations for `parse_summary_player_lines` only extended, not changed.

## Flagged for review (owner decisions — none blocking research)

1. **Tier-B player logs need live proof.** The 7 offline tests cover parser shape, storage semantics, idempotency and live-mode wiring with mocks; they do NOT prove ESPN's boxscore payload matches the parse path in production. First `live` cycle will land real rows; the author's next step is to verify `team` name resolution + `player_id` namespacing against a real boxscore before the calibration harness consumes these rows.
2. **`get_game_summary` event-id coverage**: only final games with a numeric `event_id` suffix are processed; the date-fallback ids (`ESPN-<sport>-<date>`) are skipped+journaled honestly. Real boxscore team naming is a VERIFY flag (no live data here).
3. **Resolution settlement flag** (owner): `settle_from_kalshi_resolutions` stays False (dry-run planner only).
4. **Workflow consolidation** (owner): 79 v4-era workflow files; v4 canonical remains the proposed single replacement.

## Next highest-value actions (ordered)

1. **Owner decision on the `espn_player_stats` flag** — once live rows land (first live cycle), spot-check parser team resolution on a real boxscore and mark rows VERIFY=1 only after an owner sign-off.
2. **Estimator-C slope fit + calibration report on Tier-B player logs** — 9-of-10 last10_over_counts still synthetic (needs verified finals); calibration bins can now use Tier-B rows labeled as such (research only).
3. **Owner decision on resolution settlement flag** (`settle_from_kalshi_resolutions`) — planner ready.
4. **Refresh SUGGESTIONS_AND_CHANGES.md** entries (see file).
5. **`espn_player_stats__sh6efeed33` CLI dry-run** — `python -m savehumanity.espn_player_stats__sh6efeed33 --db data/savehumanity.db` (read-only, reports errors per league).

## Files this session

- `savehumanity/espn_player_stats__sh6efeed33.py` (new) — Tier-B player logs.
- `savehumanity/collectors.py` (edited) — `parse_summary_player_lines` team extraction; `_team_name_from_team_block`.
- `savehumanity/pipeline.py` (edited) — Tier-B player-log ingest call.
- `tests/test_espn_player_stats_tierb__sh6efeed33.py` (new) — 7 tests.
- `file_registry.json` (regenerated) — content-addressed registry.
- `reports/STRATEGY_LEADERBOARD__sh6efeed33.md` + `data/strategy_leaderboard__sh6efeed33.json` (new) — fresh leaderboard.
- `reports/SESSION_2026-12-29__sh6efeed33__TIERB_PLAYER_LOGS.md` (this file).
- `SESSION_LOG__sh6efeed33.md` (new).
