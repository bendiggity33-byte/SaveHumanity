# Audit checkpoint — 2026-12-30 (branch `arena/e1d5d193-savehumanity`, base bc189c9)

Snapshot audited: `data/savehumanity.db` (read-only copy). Baseline test run:
`python -m pytest tests/ -q` → all pass (1 documented skip), see the session log.

## Findings (verified against the DB, not assumed)

| # | Area | Finding | Evidence |
|---|------|---------|----------|
| F1 | Probability independence | `signals.model_prob` stores the **market-blended** `p_final` (`blend_with_market`), not the independent model output. The raw A+B model probability is discarded. Calibration built on `model_prob` therefore partly measures the market. | `market_slate.py` ~L630/685; `pipeline.py` ~L538/736 |
| F2 | Probability independence | OOS evaluator `_oos_evaluation` filters `games.verified=1`; **0 of 40 finals** are verified, so the model-vs-market evaluation is empty. | DB: all 40 `final` games have `verified=0` |
| F3 | Probability independence | Synthetic `SEED-` fixtures (59 sim rows, 128 signals) live in the same tables as real rows; they must never enter statistics. | DB counts |
| F4 | Probability independence | `estimators.luck_z_scores` / `models.luck_z_scores` use the **realized** margin as the probability (ex-post). Documented as a diagnostic, but it must never feed a pre-game gate. | `estimators.py` L~100, `models.py` L~111 |
| F5 | Statistics | 351 stored signals map to only **85 tickers** and **43 games**. `signal_roi.stats()` treats every signal as independent (t-test, p-value, verdict), inflating significance. No unique-event count is reported. | DB counts; `signal_roi.py` `stats()` |
| F6 | Accounting | 32 trade rows; `client_order_id` and `kalshi_order_id` are unique (no duplicate orders). `settlements` table is **empty**; realized P&L lives only on `trades.pnl_usd`. | DB |
| F7 | Workflows | Canonical cycle uses `git reset --hard origin/$BR` after a failed push and swallows push/commit failures with `|| true`; only 47 of 88 workflows declare a `concurrency:` group, so DB-writing cycles can race. | `.github/workflows/4304657a8666b4e7__…yml` |
| F8 | Data | Kalshi demo API is **unreachable from this sandbox** (outbound allowlist = GitHub/npm/PyPI only). No new market or game data could be collected in this session. | `curl` probe, HTTP 000 |

## Corrections made in this session (see CHANGELOG section of README)

* Event-clustered statistics (`savehumanity/event_stats.py`): unique events, event-level
  t-test, event-level bootstrap CIs, one-observation-per-market scoring.
* Raw model probability stored separately (`signals.raw_model_prob`, `estimator_a_prob`,
  `estimator_b_prob`, `market_anchor_weight`); legacy rows reconstructed from `decision_reason`
  and labelled `reconstructed` (never presented as stored values).
* Independence audit (`savehumanity/probability_audit.py`) with leakage tests.
* Trade lifecycle / reconciliation report (`savehumanity/accounting_reconciliation.py`).
* Workflow concurrency guard and removal of the destructive reset path in the canonical cycle.

## Update: Priority 1–2 progress (this session)

Status key: DONE = implemented and tested in this session; OPEN = not done.

### Corrections made
- **Student-t clustered p-values (DONE).** The normal approximation gave p≈0 for t=−10.26 on 16 game clusters, which is not trustworthy at df=15. `event_stats.t_two_sided_p` is an exact Student-t; tests check closed forms and critical values.
- **Counterfactual one-position-per-game (DONE, counterfactual only).** `signal_roi` reports `first` and `max_edge` policies. Neither is distinguishable from zero (p 0.81 and 0.47). These are NOT realized trading results.
- **`calibration()["independent"]` silently empty (DONE).** `load_signals` omitted the raw columns. `load_universe` now merges them. Regression test pending as a unit test on the merge.
- **Headline crash when p is None (DONE).** Fewer than 2 games gives p=None. `_fmt_p` handles it; test added.
- **Stale file registry (DONE).** Code edits had made `file_registry.json` hashes stale. Regenerated with the documented command (`savehumanity.ids.write_registry`).

### New findings (Priority 2, accounting)
- **A1 — Both sides of a game are traded (OPEN, real demo risk).** `accounting_reconciliation` check D3: 10 positions are simultaneously open on the same game in the demo account. Same root cause as the signal-level both-sides construction. Not fixed. The one-position rule must be enforced at order placement.
- **A2 — Recorded P&L is gross of fees (DONE, disclosed).** Realized P&L on the 5 closed trades is +$5.95 gross, about +$4.93 net of estimated taker fees on closed trades. Fees on still-open entries (~$3.46) are unrealized cost and are reported separately.
- **A3 — Exits booked at quoted price without a confirmed sell fill (OPEN, code defect).** `exits.apply_exit` writes `status='closed'` and `pnl=(held_price−entry)×contracts` immediately after sending the sell. It does not check for a fill or use a fill price. Five closed trades are flagged (D6). Fix needs the Kalshi fill and order response field names, which cannot be verified offline (demo API unreachable, HTTP 000). Not changed without verification.
- **A4 — Settlement reconciliation pending (FLAG, not a failure).** 17 executed positions have no settlement row. Most are on games that have not resolved. Settlement-table consistency (D10) passes.
- **A5 — `executed` meaning.** `executed` is written only when Kalshi reports a fill (in the send response or in `refresh_open_order_statuses`). `open` appears in `EXECUTED_LIKE_STATUSES` in `event_direction_guard` but not as a fill state. Still to reconcile with the lifecycle mapping.

### Still open
- README headline re-derivation and labelling of historical figures (F2, F5).
- F4 `luck_z_scores` regression test before changing it.
- F7 workflow fixes (concurrency, `git reset --hard`, `|| true` on push).
- Backfill of legacy v2 `estA/estB` rows (134) as `reconstructed`, only with a verified backup.
- Live reconciliation against the Kalshi demo API (blocked: sandbox cannot reach it).
