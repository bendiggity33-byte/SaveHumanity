# SESSION LOG — `sh_e46e5cc7`

- **Branch:** `arena/e46e5cc7-savehumanity`
- **Base commit:** `ad88931d3cac638f42a5ac24266d3e6c93320fd7`
- **Date (UTC):** `2026-12-28`
- **Environment:** Python 3.11.2 stdlib (no third-party packages installed; offline sandbox with no Kalshi demo credentials)

## Deliverables Created
- `scripts/gate_leaderboard__sh_e46e5cc7.py` — Pure-stdlib Permanent Strategy Leaderboard & 10-Gate Ablation Engine.
- `data/sh_e46e5cc7__strategy_leaderboard.json` — Structured JSON payload with full & 70/30 chronological OOS metrics.
- `reports/TRADE_ANALYSIS_AND_LEADERBOARD__sh_e46e5cc7.md` — Markdown report with leaderboard, gate-count ablation (`0..10`), single-gate marginal ablation, category breakdown, entry-price buckets, `SUGGESTIONS & IMPROVEMENTS`, and `FLAGGED FOR REVIEW`.
- `tests/test_gate_leaderboard__sh_e46e5cc7.py` — `unittest` suite (7/7 passing in 0.002s).

## Key Verified Findings (`n = 32,658` replay trades, mode `research_replay_mtm`)

- **Settlement basis (critical):** Only `506` trades (`1.55%`) exit at a settled 0/1 price. The rest exit at mid-trade mark-to-market prices. All headline ROI is therefore MTM unless labelled settled.
- **Mirror pairs:** `sharp_momentum_{h5,h20,h5_quoted}` and `sharp_reversion_{...}` trade the same events on opposite sides in 100% of shared events (`7,835` h5, `7,835` h20, `39` quoted). They are one hypothesis, not independent confirmation.
- **Settled-only ROI:** `sharp_reversion_h5` `+17.47%` (n=124, win 25.8%); `sharp_reversion_h20` `+16.19%` (n=126); `sharp_momentum_h5` `-18.65%`; `sharp_momentum_h20` `-17.40%`. Samples are small and subject to held-to-settlement selection bias.
- **Verdicts (revised):** No strategy is PROMOTE. Reversion variants are MONITOR (settled Wilson-lo below 40%). Momentum variants are ELIMINATE. The `_quoted` variants are n=39 and labelled MTM-unverified.
- **Correction made this session:** the previous revision marked reversion strategies PROMOTE on MTM evidence. That was wrong and has been reverted by the settlement-aware verdict rules.
- **Data fix:** the sharp-move loader read a nonexistent `delta` field and reported 0 events >= $0.10. It now reads `move` (or `to_price - from_price`). Archive: `466` events, `466` >= $0.10, `270` >= $0.20.
- **Gate result (MTM only):** Best MTM OOS gate count is K>=6 (`-2.55%`). All MTM gate results are unverified against settlement.
- **Inverted G04 effect (MTM):** side aligned with jump direction `-35.21%`; failing G04 (fade) `+29.28%`. This is the mirror-pair effect above.
- **Synthetic isolation:** 10 SYN rows in `data/f923378ea65bccf3__TRADE_LOG.csv` excluded from real ROI.
- **Hash-chained ledgers:** `data/LEDGER.jsonl` (`14,251`) and `data/ledger_export.jsonl` (`672`) present.

## Verification
- `python3 scripts/gate_leaderboard__sh_e46e5cc7.py` — exit 0 (`32,658` trades, `6` strategies).
- `python3 -m unittest -v tests/test_gate_leaderboard__sh_e46e5cc7.py` — `Ran 11 tests — OK`.

## Next Hypotheses (pre-register before testing)
- H1: Settled-only sharp-move reversion has positive ROI after fees, with n>=30 and Wilson-lo>40%. Test: collect settled outcomes for `hca571eda900` events.
- H2: Gate G04 (fade direction) is the dominant signal; test whether G01/G05 pruning improves settled ROI.
- H3: Category-specific performance diverges (NBA vs NFL vs Crypto/Weather/Politics). Requires per-category settled sample sizes.

