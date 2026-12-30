# Checkpoint — SAVEHUMANITY critical engineering improvements

Session: `arena/f0b5f8d9-savehumanity` · Date: 2026-12-30 (UTC) · Branch base: `bc189c9`
Scope: Priorities 1, 2, 3 (in part), 5 (in part), 6, 7 (in part), 8. Demo-only
throughout; no real-money path enabled; nothing fabricated.

All figures below were **executed** this session. The canonical test suite
(140 test files, ~1,996 tests) was run in full three times: the first run
failed only on this session's new files missing from the committed
`file_registry.json` (rebuilt); the second run found two fixture/workflow
issues fixed in the same turn; the final run exited 0 with every test passing
(plus one long-standing `x` skip). Derived-artifact gates
(`scripts/regenerate_derived_artifacts.sh --check`) and the authoritative
dashboard `--check` both report MATCH against the migrated canonical DB.

---

## Priority 1 — probability independence ✅ FIXED (emit + score + migrate)

### Defect (verified)
Both emitters stored the **market-anchored blend** in `signals.model_prob`:
`p_final = w · 0.5·(A+B) + (1−w) · market`. Every "model vs market" score
therefore compared the market partly to itself, and the README's
"Brier 0.2048 vs 0.2138 — model beats market" claim was circular.

### Fixes
- `savehumanity/probability_independence.py` (NEW): canonical taxonomy
  (independent / market / blended / estimator A/B/C), `decompose_probabilities`
  + `validate_decomposition`, same-row scoring of independent vs market with
  leakage exclusion + first-per-event dedupe, calibration bins/ECE,
  event-cluster bootstrap CIs, chronological walk-forward blend fitting,
  legacy reconstruction (read-only).
- `savehumanity/db.py`: schema v2. Simulations gain
  `independent_model_home_win` / `market_anchored_home_win`; signals gain
  `independent_model_prob, blended_prob, estimator_a/b/c_prob, prob_kind`;
  new `order_fills` table; partial UNIQUE index `idx_settlements_one_per_trade`.
  Migration backfills simulation columns from legacy semantics and marks
  legacy signals (`legacy_market_blended` / `prop_identity`) **without
  rewriting historical `model_prob`**.
- `savehumanity/pipeline.py` + `savehumanity/market_slate.py`: both now emit
  estimator A/B[/C] side-converted, independent → `model_prob`,
  blend → `blended_prob`, `prob_kind=emitted_v2`. Betting math (EV, stakes,
  gates) still uses the blend as the *decision* probability — unchanged.
  Market-slate `EDGE_VS_MARKET` now gates on the **independent** edge
  (was blended; EV/staking stay blended).
- `pipeline._oos_evaluation` rewritten: one latest pre-tip prediction per
  verified-final game; at/after-tip sims excluded and counted; scores the
  `independent_model_home_win` column (legacy fallback: `blended_home_win`),
  with the market-anchored blend scored separately.
- Consumers repointed: `signal_roi.calibration` (new `_independent_prob`),
  `deep_analysis.calibration`, and `gate_tournament.load_signals` now carries
  the v2 columns. README claim retracted in place.

### Honest numbers (canonical DB, 2026-12-30)
63 settled signals / 16 events. Independent (v2-era rows only, n=4): Brier
0.24587, log-loss 0.68484, accuracy 0.50. Estimator A (n=63): Brier 0.22029,
log-loss 0.63252, accuracy 0.63492. Market: Brier 0.21207, log-loss 0.60891,
accuracy 0.68254. Legacy blend: Brier 0.20688. Paired estimator-A − market
Brier **+0.00822**, event-cluster 95% CI **[−0.082, +0.090]**.
**Conclusion: "model beats market" was circular and is retracted; at n=63 /
16 events the independent model does not beat the market.**

### Backfill (applied to canonical DB)
351 signals examined: `simulations_join` 64, `prop_identity` 64,
`v1_algebraic_from_disagreement` 89, `reason_rounded_estA_estB` 134.
Independent non-null: 262. Estimator A non-null: 287. Simulations 99/99.
Rerun examines 0 rows (idempotent). Backup kept at
`/tmp/pre_migration_backup_20261230.db` (sandbox-local).

---

## Priority 2 — trade accounting / ROI ✅ FIXED (taxonomy + fees + dedup + fills)

### Defect (verified)
Gross PnL with inconsistent fees; resting orders indistinguishable from
filled positions; NO fills-reading capability anywhere in the canonical
client; `kalshi_client` had no `get_fills`.

### Fixes
- `savehumanity/trade_accounting.py` (NEW): order lifecycle taxonomy
  (`submitted / resting / partially_filled / filled / rejected / cancelled /
  expired / realised`), `reconcile_trades` (duplicate ids & settlements,
  fill-proof, PnL recomputation), `actual_demo_accounting` (filled/realised
  only, gross + net-of-estimated-taker-fee), `counterfactual_signal_accounting`
  (labelled hypothetical), read-only loaders.
- `savehumanity/kalshi_client.py`: added read-only `get_fills()` (signed GET
  `/portfolio/fills`; places nothing).
- `trade_accounting.ingest_fills`: idempotent writer into `order_fills`
  (PK on exchange fill id, else canonical-payload hash; INSERT OR IGNORE).
  Fees come from the payload when present, else taker-schedule estimates
  flagged as such. Writes evidence only — never touches trades/PnL.
- `savehumanity/settlement.py`: duplicate-settlement guard
  (`_settlement_exists`, both paths) + writes estimated taker fee to
  `trades.fees_usd` when the column exists. `pnl_usd` stays GROSS (frozen
  convention); net is reported by the accounting layer.

### Actual demo account (canonical DB, executed)
32 demo trades. Realised: 5 trades / 4 events, stake $14.71, gross +$5.95
(ROI +40.5%), estimated taker fees $0.72, net-est +$5.23 (ROI +35.5%).
Max drawdown −$2.42. **n=5 is meaningless as profitability evidence —
labelled NO EVIDENCE everywhere it appears.** Open filled-unverified: 17
($70.26 exposure). Resting intentions: 10 ($21.96) — never counted as
positions. Anomalies: 5× `realised_without_settlement_row` (PnL is exit-engine
booked), 5× `realised_missing_outcome` (outcome NULL → gross PnL cannot be
recomputed). **No fill records exist in the DB (0 rows), so fill prices/fees
remain unverifiable for historical trades; v2 + `get_fills`/`ingest_fills`
close this going forward.** One closed trade's booked PnL matches neither
gross win nor loss — flagged by reconciliation, unexplained.

---

## Priority 3 — statistical validation ◐ PARTIAL (clustered stats shipped)

- Unique-event counting everywhere (63 signals = 16 events is the canonical
  example); event-cluster bootstrap CIs (`probability_independence`);
  chronological walk-forward with no event straddling train/test;
  one-prediction-per-game OOS scorer; "<20 events ⇒ NO EVIDENCE" verdicts.
- Tournament + dashboard report n, unique events, EV, calibration, win rate,
  ROI, drawdown and uncertainty; losing configurations retained and printed.
- **Not done:** full chronological walk-forward re-backtest of all strategies
  on expanding verified history (blocked by data: all 94 `games` rows have
  `verified=0`, so the OOS scorer honestly returns n=0 on the canonical DB).

## Priority 4 — historical data ◐ DOCUMENTED (no fabrication)

- Category sufficiency table in the authoritative dashboard (execution-joined
  resolved history, not raw market counts): NBA MARGINAL (59 tick-joined
  resolutions), NFL MARGINAL (30), NCAA MBB/WBB MARGINAL (48 each), NCAA FB /
  Weather / Economics / Crypto / NHL / Esports / Other INSUFFICIENT (resolutions
  without usable price history), Culture / Elections / Mentions / Finance /
  Commodities / Soccer NO RESOLVED HISTORY, Companies NO DATA.
- No observations fabricated; no synthetic data passed off as real. Expanding
  tick-joined history requires live collection runs with demo credentials
  (unavailable in this sandbox) — see Blockers.

## Priority 5 — simulation accuracy ✅ FIXED (seeds, real SD, convergence)

- `savehumanity/simulation.py`: `event_seed(base, event_id)` (sha256-derived,
  deterministic per event) wired into BOTH pipeline (by game_id) and
  market_slate (by ticker) — was one shared global stream.
- Prop `sim_sd` is now the **measured SD of the simulated distribution**
  (was the input `season_sd` echoed back); `edge_z` uses the measured SD
  (input SD kept as `input_season_sd`, fallback only if sim SD = 0).
- Convergence diagnostics: `mc_stderr_sim`, `mc_split_half_diff`.
- Estimator A (margin/Φ) and B (player EP / winpct logistic) validated;
  C (Pythagorean) stays research-only. `strategies.evaluate_predictions`
  refuses tuning below n=30.
- **Not done:** per-league/market OOS validation tables (needs verified finals
  — n=0 today); injury/usage/pace model refits (no new data source available).

## Priority 6 — gate tournament ✅ SHIPPED (executed on canonical DB)

`savehumanity/gate_tournament_controlled.py` (NEW) → 
`reports/GATE_TOURNAMENT_CONTROLLED.md`, `data/gate_tournament_controlled.json`.
Identical 63-signal / 16-event universe; k=1..10 sweep with hard-gate,
independent-EV and no-hard research variants; ablation; single-gate
discrimination; category/price/strategy breakdowns; event-cluster CIs.

- Production rule (≥8/10 + hard gates): n=12 / 12 events, ROI +34.1%,
  cluster CI [−46.4%, +112.7%] → **NO EVIDENCE** (<20 events). CI includes 0
  at every k. **Do not tune k on this sample.**
- Hard-gate sweep is flat k=1..8 because `RISK_LIMITS` passes on only 12/63
  rows (authenticated-client selection effect — caveated in the report).
- No-hard research sweep shows unconditional ROI ≈ −(overround + fees)
  (−5.1%, tight CI) because the slate emits on both legs of every event.
- Single-gate descriptive edges: `risk_limits` +44.2pp (selection-confounde
...[truncated 8184 chars]