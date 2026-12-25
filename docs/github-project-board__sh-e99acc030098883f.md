# Central coordination board (GitHub Project substitute — see Limitations L4)

Status key: unclaimed / in-progress / done / needs-review. Claim by writing your session id + file scope here in a commit BEFORE touching files. Scopes must not overlap; shared outputs (state/, reports/trade-analysis, dashboard/, manifest, SUPREME MASTER doc) are integration-agent only. Handoff allowed if a claim is >60 min stale with no progress (record it).

| Task | Status | Owner session | Files touched | Dependencies | Notes |
|---|---|---|---|---|---|
| Core engine (estimators, gates×10, sim, staking) | done | arena/dc1ff319-savehumanity | `sh8c4f2a9e1b7d6c/{estimators,gates,simulation,staking,core,config}.py` | — | 18 unit tests pass |
| Tamper-evident ledger + pre-registrations | done | arena/dc1ff319-savehumanity | `sh8c4f2a9e1b7d6c/ledger.py` | — | chain verified in cycle |
| Kalshi demo client (Ed25519, REST/WS) | done (code) / needs-review (live) | arena/dc1ff319-savehumanity | `sh8c4f2a9e1b7d6c/kalshi.py` | Repo secrets (F1) | RFC 8032 vector verified |
| Official ingest adapters + injury PDF diff | done (code) | arena/dc1ff319-savehumanity | `sh8c4f2a9e1b7d6c/ingest.py` | Actions egress | PDF text extract step = Suggestions #7 |
| Price-time tracker + jump flags | done (code) | arena/dc1ff319-savehumanity | `sh8c4f2a9e1b7d6c/tracker.py`, `track-prices__sh-c381cb03ea3d645f.py` | Actions cron | ≥$0.10 detector + news links |
| Weather revision analysis | done (code) | arena/dc1ff319-savehumanity | `sh8c4f2a9e1b7d6c/weather.py` | NWS live (Actions) | Sample corr(revision,Δprice)=+0.845 |
| Reports + dashboard (projection/bet split) | done | arena/dc1ff319-savehumanity | `sh8c4f2a9e1b7d6c/{reports,dashboard}.py` | — | Generated each cycle |
| GitHub Actions workflows (5) + Pages | done (code) / needs-review (first runs) | arena/dc1ff319-savehumanity | `.github/workflows/*__sh-*.yml` | Secrets (F1) | Auth-check workflow is the verification gate |
| Live demo execution + first real (demo) fills | unclaimed | — | `state/trades__sh-171d7d74b2e9da57.jsonl` (integration only) | F1, Actions egress | Claim before enabling `--live-demo` beyond auth-checked cycle |
| Gate ablation at n≥100 settled | unclaimed | — | `reports/suggestions__sh-00991142a8fd2b69.md` | Live settlements | New pre-registration required for threshold changes |
| Exact arena pins refresh | unclaimed | — | `data/arena_coordinates__sh-f861e7a081d9186c.csv` | Official arena pages | F3 |

## Session claim log
- arena/dc1ff319-savehumanity — claimed all rows above at build time; integration agent for this deliverable.
- arena/dc1ff319-savehumanity (continuation) — claimed increment scope only: `sh8c4f2a9e1b7d6c/ingame.py`, PDF extraction in `ingest.py`, `cli.py` (portfolio/ablate/evals), CLV in `engine.py` settlement, ablation fn in `reports.py`, NCAAF sample game + arena rows + closing prices in `data/`, tests, integration docs (board/limitations/suggestions/flagged/master/manifest). No other session's files touched. Progress commented on Issues #17/#18/#19.
- arena/dc1ff319-savehumanity (increment 3) — claimed: `sh8c4f2a9e1b7d6c/wsfeed.py`, WS/exit-review/discovery in `tracker.py`, `reports.py` (exit-review section + OOS log-loss), `cli.py` (ws-track), `track-prices__sh-c381cb03ea3d645f.py`, `.github/workflows/ws-tracker__sh-411b692f6e42df65.yml`, tests, integration docs. Smoke test caught+fixed unhandled connect exception in run_ws_loop.
- arena/dc1ff319-savehumanity (increment 4, integration/final-verification) — claimed: time-price analytics in `tracker.py`, revision-lag backtest in `weather.py`, report §6/§8 rendering in `reports.py`, wiring in `cli.py`, tests, full 65-link audit, integration docs. Verified: all 64 manifest URLs + master doc HTTP 200.
- arena/dc1ff319-savehumanity (increment 5) — claimed: totals in `core.py`/`simulation.py`/`engine.py`/`reports.py` + sample totals, SH-EXIT-v1 prereg freeze in `engine.py`, tests, docs. Integration: merge-tree vs origin/main clean except .gitignore/README/dashboard-index.html — analysis posted to Issue #32, deliberately NOT self-merged (shared outputs = integration agent; parallel merges in flight).
- arena/dc1ff319-savehumanity (increment 6) — claimed: spread in `core.py`/`simulation.py`/`engine.py`, league field + by-league ablation + prop ranking in `reports.py`, sample spreads, tests, docs. Opening PR to main for integration agent (conflict recipe in PR body + Issue #32). PR #61 MERGED 2026-12-25 (8df8d2f).
- arena/e53df22d-savehumanity (increment 7, on post-merge main) — claimed: bot commit-back hardening (rebase-before-push + concurrency groups) in the 5 workflows of this pack; board doc. No other sessions' files touched.
