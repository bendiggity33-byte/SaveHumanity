# Session checkpoint — arena/d41d9813-savehumanity (2026-12-29, Kalshi GitHub 4.0)

Branch: `arena/d41d9813-savehumanity` (from `0138910` on main). DEMO ONLY.
Resume commands are at the bottom; this file is the handoff.

## P0 found and fixed: Kalshi demo read-host migration (410)

- Evidence: `pipeline_summary.json` (2026-12-29T02:29Z cycle) —
  `Kalshi market fetch failed: HTTP 410 GET /markets?... read_endpoint_moved —
  Use https://external-api-read.demo.kalshi.co`.
- Kalshi docs (API Environments and Endpoints, verified via web search this
  session): demo trading host `external-api.demo.kalshi.co` stopped accepting
  GETs 2026-12-28; all GETs (public + signed account reads) → demo READ host
  `external-api-read.demo.kalshi.co`; POST/PUT/DELETE stay on trading host;
  paths/signing unchanged.
- Fix in canonical package:
  - `savehumanity/config.py`: `KALSHI_DEMO_TRADE_BASE_URL`,
    `KALSHI_DEMO_READ_BASE_URL(S)`; legacy `KALSHI_DEMO_BASE_URLS` retained.
  - `savehumanity/kalshi_client.py`: `resolve_read_base_url` /
    `resolve_trade_base_url`; allowlist admits read host, still refuses
    production/lookalike hosts; `KalshiClient(read_base_url=...)`; per-method
    routing on every attempt (GET→read, writes→trade; shared host kept for
    writes); response-origin check uses the effective base.
  - GET-only paths prefer read host: `settled_history__sh04453c81._demo_base`,
    `kalshi_markets` provenance URL, `maxexec_c57367ad` probe,
    `validation.DEMO_MARKET_URL_PREFIXES`, `arena_d6aa` client (`read_demo_url`).
  - Tests: `tests/test_kalshi_read_host_shd41d9813.py` (routing per configured
    host, resolvers, lookalike/production refusal, mutation fail-closed,
    signing path unchanged, arena_d6aa routing).
- Live verification in-session (fetch tool, unsigned GETs): exchange/status,
  23 per-ticker market GETs, and a KXNBAGAME open-list GET all succeed on the
  read host. Bash egress to Kalshi is blocked in the sandbox; full signed
  verification is the Actions auth-check (secrets `KALSHI_KEY_ID` /
  `KALSHI_PRIVATE_KEY`, read-only first).

## Realized settlement — trades 3–9 (first fee-accurate realized ROI)

Snapshot: `data/kalshi4_0_snapshot__shd41d9813.json` (14 finalized legs,
9 active quotes = 23 tickers, retrieved 2026-12-29). DB `market_resolutions` contained
zero traded legs (ingest died with the 410) — DB left **unmutated**;
booking stays behind owner flag `settle_from_kalshi_resolutions` (#182 first).

- Settled executed: n=7, 3W/4L, cost $16.40, gross +$4.60, taker fees $0.7926,
  **net +$3.8074, ROI_net +23.2%**, max drawdown $4.89 (settlement-ordered).
- Incl. early-closed (stored −$0.59): realized net **+$3.22**.
- Counterfactuals: trade 1 hard-stop exit saved $1.42 vs hold; trade 2 thesis
  exit gave up $2.90 vs hold (n=2 — S40 requires n≥20).
- Active executed (8): MTM at fetched bid, net entry+exit fees = **−$3.88**.
- Resting trades 18–19: fill unverified, excluded from totals.
- Cross-check: prior independent session sh726d6842 bridge = same 3W/4L,
  net +$3.77 (fee-treatment difference only).

## Calibration + gate ablation (51 realized signals, 27 legs deduped)

- Model Brier 0.206 vs market 0.218 (deduped); log-loss 0.601 vs 0.622;
  directional accuracy 0.667. Reliability bins n≤9 — hypothesis only (L38).
- Gates (mean realized EV/contract, all logged): 6/10 +$0.061 (n=10),
  7/10 −$0.149 (n=22), 8/10 +$0.100 (n=12), 9/10 +$0.222 (n=6), 10/10 −$0.41
  (n=1). Non-monotonic at 6/10 — small-n noise; ≥8 remains positive.
  BET +$0.100 (n=10) vs REJECT −$0.038 (n=41). EDGE_EV failures −$0.069
  (n=34) despite 53% win rate.
- Frozen candidate S39: keep ≥8/10 + EDGE_EV/EDGE_VS_MARKET hard + 1-unit
  tiers; re-judge after ≥30 newly settled signals. No live threshold changed.
- Tournament regenerated: `reports/STRATEGY_LEADERBOARD__shd41d9813.md`
  (emitting config 8 counterfactual bets, walk-forward stable halves;
  model-implied ROI — realized counterpart is the report §3).

## Universe / injury audit (honest nulls)

37,464 demo markets / 25 categories; 16.3% empty-book; 39,966 ticks /
26,836 tickers; 4,244 move alerts (9 on settled legs, 7 toward winner —
includes empty-book artifacts). Injuries: seed-only (20 rows, `seed://synthetic`);
0 non-seed simulations → injury hypothesis has zero real-data n (S41).

## Files this session

Code: `savehumanity/{config,kalshi_client,kalshi_markets,validation,settled_history__sh04453c81,maxexec_c57367ad}.py`,
`savehumanity/arena_d6aa/{config,kalshi_client}.py`,
new `savehumanity/kalshi4_research__shd41d9813.py`.
Tests: `tests/test_kalshi_read_host_shd41d9813.py`,
`tests/test_kalshi4_research__shd41d9813.py`.
Data/reports: snapshot + research JSON + leaderboard CSV/JSON,
`reports/SESSION_2026-12-29__shd41d9813__KALSHI4_RESEARCH.md`,
`reports/STRATEGY_LEADERBOARD__shd41d9813.md`.
Docs: this log, README session section, SUGGESTIONS (S37–S41),
SUPREME_MASTER_RESEARCH_LINKS, LIMITATIONS (L35–L38), PROJECT_BOARD,
`file_registry.json` rebuilt.

## Resume / next steps (in order)

1. Merge branch → Actions v4 cycle: auth-check (read-only) → collect mode
   (read host must return 200s; watch for any residual 410) → live mode.
2. Review resolution-planner dry-run output each cycle; reconcile resting
   fills (#182) before any `settle_from_kalshi_resolutions` flip (owner).
3. Re-run research module as new legs finalize (Dec 28–31 trades):
   `python -m savehumanity.kalshi4_research__shd41d9813 --db data/savehumanity.db --snapshot <fresh snapshot> --out-md reports/SESSION_<date>__shd41d9813__KALSHI4_RESEARCH.md --out-json data/kalshi4_0_research__shd41d9813.json --out-csv data/kalshi4_0_strategy_leaderboard__shd41d9813.csv`
   (refresh the snapshot JSON first via read-host GETs; mirror its schema).
4. Accumulate falsification data for S39 (≥30 new settled signals) and S40
   (≥20 exit counterfactuals); official injury ingest (S41) in Actions.
5. Owner consolidation: delete/route legacy `src/`+`system/` host copies (L35).

## Verification commands

```bash
pip install -r requirements.txt
python -m pytest tests/test_kalshi_read_host_shd41d9813.py tests/test_kalshi4_research__shd41d9813.py -q
python -m savehumanity.kalshi4_research__shd41d9813 --db data/savehumanity.db --snapshot data/kalshi4_0_snapshot__shd41d9813.json --out-md reports/SESSION_2026-12-29__shd41d9813__KALSHI4_RESEARCH.md --out-json data/kalshi4_0_research__shd41d9813.json --out-csv data/kalshi4_0_strategy_leaderboard__shd41d9813.csv
python -m pytest tests/ -q   # full suite; file_registry rebuilt at session end
```
