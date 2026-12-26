# Limitations & flagged-for-review — session sh-c1e62bc3

Manual-review log for this session's additions (canonical limitations live in
`reports/LIMITATIONS.md`; other agents' logs unchanged).

| # | Limitation | Evidence | Workaround / owner action |
|---|---|---|---|
| L1 | No settled candidates in seed DB ⇒ ablation verdicts are INSUFFICIENT_N, ROI rankings empty. | Cycle output: 8 candidates, 0 settled (seed provenance rejects all). | Run the Actions live cycle with demo secrets; settlement joins verified finals to placed demo trades canonically. |
| L2 | Kalshi demo credentials unavailable in sandbox (no env keys; secrets API 403 for integration token; sandbox egress cannot reach Kalshi hosts). | `gh secret list` → 403; auth probe `{"ran": false, ...}` logged in report. | Workflow runs read-only auth check first; owner must set `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` repo secrets. |
| L3 | Replacement efficiency 0.85 and flat per-period in-game exit hazard are assumptions, not measured rates. | Canonical `REPLACEMENT_EFFICIENCY`; hazard is a caller-set scenario parameter (default 0.02/period). | Calibrate: hazard from historical in-game exit logs; efficiency from OOS injured-vs-healthy scoring residuals. Test pre-registered in report Q2. |
| L4 | Period margin deltas are iid normal with sd split evenly; no pace/OT/foul dynamics, no garbage-time effects. | `injury_flow__shc1e62bc3.py` docstring. | Acceptable for Gate-G7 swing sizing; refine with possession-level sim only if ablation shows G7 (INJURY_RISK) mis-pricing. |
| L5 | `file_registry.json` regeneration overlaps claim #106 (registry scope). | Issue #106 title; registry is deterministic repo-relative JSON. | Rebase-safe; integration agent to confirm final hash set after all parallel PRs merge. |
| L6 | NCAA MBB flow uses 2 half-periods (no quarters in that competition's data feed shape used here). | `PERIODS` map. | Fine-grained halves available if prop markets split by half. |
| L7 | Ablation "won" derivation assumes trades.outcome ∈ {yes,no} joins signals by id; multi-leg/parlay records need outcome at leg level. | `run_cycle._load_records`. | Canonical settlement writes per-trade outcomes; parlays settle as single trades canonically. Verify when first parlay settles live. |
| L8 | Pre-existing failure on arrival: stale `file_registry.json` (1 test). | pytest before changes. | Regenerated in this PR; if it recurs, someone merged without regen — CI now guards it. |
