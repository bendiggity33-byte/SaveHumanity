# Session Log — arena/6cc22927-savehumanity (sh_6cc22927)

Claim: Issue #211. Scope was isolated (`sh_6cc22927/` + `savehumanity/gate_taxonomy.py`
+ two evidence-based category rules in `savehumanity/config.py` + tests) because
multiple parallel agents hold claims on canonical reports/dashboard/data.

## What was delivered

1. **Gate-taxonomy crosswalk** (`savehumanity/gate_taxonomy.py`), answering OPEN_QUESTIONS #12:
   the three ten-gate rosters (sports, market_slate, legacy_context G01–G10) mapped to stable
   canonical keys, with the threshold differences that matter (legacy spread ≤0.10/OI>0 vs
   execution ≤0.06/OI≥50; legacy EV>0 vs execution EV≥0.03; rest_travel weighted only in
   legacy, advisory in execution; sample_mc/concentration/event_integrity execution-only).
   No decision logic changed. `classify_profile()` names any roster exactly.
2. **Deep trade analysis** (`sh_6cc22927/deep_analysis__sh6cc22927.py`, read-only DB):
   every one of the 10 demo trades with entry/exit reasoning, stake, ROI; ROI by event type;
   ranked PnL table; top-rejected-by-EV counterfactual table; gate pass-rates and the
   RISK_LIMITS failure decomposition (89.6% of top failure values are `units=0` — the staking
   ladder's upstream outcome, not a risk defect); correlations (latest-sim join, n=104);
   price×time microstructure; ≥$0.10 jump/news coverage; weather study status; category
   reclassification evidence; 10 open questions each with its exact test.
   Outputs: `TRADE_ANALYSIS_STRATEGY_RESEARCH__sh6cc22927.md`, `dashboard__sh6cc22927.html`,
   `deep_analysis__sh6cc22927.json`.
3. **Evidence-based category rules** in `categorize_series`: `*SNOWM` → Weather (all 232 demo
   titles verified "Snow in <city> … inches"), `KXVLEAGUE1*` → Soccer (goals/BTTS titles),
   `KXARTISTSTREAMSY` → Culture (Luminate streams). Re-running current rules read-only:
   stored "Other" 10,686 → 137. One stale assertion in
   `tests/test_deep_analysis__sh3907b619.py` updated to the verified mapping.
4. **File registry** regenerated via `savehumanity.ids.write_registry` (1934 files).

## Verification performed

- New tests: `tests/test_gate_taxonomy__sh6cc22927.py` (7) + `tests/test_deep_analysis__sh6cc22927.py` (3), incl. the real legacy `gates.evaluate_gates` emitting exactly the crosswalked keys.
- Full suite re-run after changes (see PR body for counts).
- Isolated seed E2E: `python -m savehumanity.pipeline --mode seed --db /tmp/... --artifact-root /tmp/...` exit 0; 8 signals, 80 gate rows, 0 trades (seed never bets — PROVENANCE hard gate by design), all 9 dashboard pages + 9 reports written.
- Read-only auth-check: `--mode auth-check` exits 0 with `authenticated:false` and the expected "secrets not set here" error (secrets live only in GitHub Actions).

## Key findings (from the report)

- Closed-trade ROI −12.19% is on n=2 ($4.84 stake): noise. 8 positions still resting;
  `settlements` and `market_resolutions` are empty, so no strategy ROI claim is possible yet.
- Trade #1 remains the canonical incident: $0.02 entry, disagreement 0.52 — now hard-blocked by
  EDGE_VS_MARKET (min ask $0.10, max sane gap 0.20) and exited by HARD_STOP for −$1.25.
- ≥$0.10 jumps: 4,231 moves, only 21 (0.5%) carry news URLs; settlement-like prints are 1.3%.
  News attribution is an ingestion gap, not evidence jumps are unexplained.
- Weather revision study cannot start: 100% of stored revisions are SEED_SYNTHETIC.
- 17.5% of price ticks are placeholder 0/1 quotes — spread-by-time buckets must exclude them.

## Limitations / flagged for review (manual review items)

- Sandbox egress blocks Kalshi demo, NWS and stats.nba.com (TLS reset/DNS failure probed
  2026-12-28): no live call was made from here; live behaviour is proven by tests + Actions runs.
- No demo orders were placed by this session (read-only analysis per isolation scope).
- Stored DB `category` labels self-heal on the next live ingest; until then per-category
  counts in older canonical reports understate the reclassified categories.
- Integration agent: merge this session's findings into canonical
  `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` / `LIMITATIONS.md` and the master links doc;
  this session deliberately did not edit shared outputs owned by other claimed sessions.
