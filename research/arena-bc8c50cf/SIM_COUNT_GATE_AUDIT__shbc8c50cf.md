# Simulation count vs SAMPLE_MC gate — audit (session arena/bc8c50cf)

Generated from `savehumanity/sim_count_gate_audit__shbc8c50cf.py` (read-only on `data/savehumanity.db`).
Machine-readable output: [`SIM_COUNT_GATE_AUDIT__shbc8c50cf.json`](./SIM_COUNT_GATE_AUDIT__shbc8c50cf.json).
Tests: [`tests/test_sim_count_gate_audit__shbc8c50cf.py`](../../tests/test_sim_count_gate_audit__shbc8c50cf.py) (6 pass, 1 strict xfail).
Related: #277 (simulations idempotency), #293 (archive-preserving dedup migration), #275 (gate ablation).

## 1. Bottom line

- A **real validation defect** exists in the canonical pipeline. Workflows set the simulation count to **6,000**, but the `SAMPLE_MC` gate requires **≥10,000** simulations and a Monte-Carlo stderr **≤0.005**. At 6,000 the gate **cannot pass** for any probability outside roughly [0.184, 0.816].
- Stored data confirms it: **50 of 50** `SAMPLE_MC` verdicts from 6,000-simulation runs **fail**. **193 of 193** from 20,000-simulation runs **pass**.
- **Decision impact on stored data: zero.** Counterfactually, no REJECT would flip to BET if `SAMPLE_MC` had passed, because the six signals that would reach 8/10 are all blocked by a hard gate (PROVENANCE or RISK_LIMITS). Upper-bound flip count: **0**.
- **Measurement impact: material.** Any statistic that uses `SAMPLE_MC` pass rates, or any gate-count ablation that mixes 6,000- and 20,000-simulation rows, is confounded by simulation count. Earlier analysis text saying "SAMPLE_MC passes 193/193" is true only for the 20,000-simulation subset. Across all 243 signals it is 193/243.
- **I did not change the workflows, the config, or the gate.** The frozen pre-registered specs and the live demo cycle (with open incident #182) are governed by owner decision. The fix needs a new pre-registered version (see §5).

## 2. Evidence

| Simulation count (`simulations.n_sims`) | Rows | Games | Source |
|---|---:|---:|---|
| 20,000 | 52 | 4 | Seed cycles 2026-12-25 to 12-26 (ids 1–52, 13 per game) |
| 6,000 | 4 | 4 | Cycle 2026-12-29 (ids 53–56, one per game) |

Note: the 13 rows per game at 20,000 are exact duplicates (legacy, see §4). The 6,000 rows are distinct from each other and from the 20,000 rows.
The `signals` gate counts (243 signals, 50 with an n=6,000 `SAMPLE_MC` value) come from the validation path, which records its own simulation count per signal.

`SAMPLE_MC` gate by simulation count (from `validation_gates`):

| n_sims | Rows | Passed | Pass rate | Below 10,000 floor |
|---:|---:|---:|---:|:---:|
| 6,000 | 50 | 0 | 0.0% | yes |
| 20,000 | 193 | 193 | 100% | no |

Stored `value` strings show the cause directly: `n=6000 stderr=0.0059…0.0065` fails `sims>=10000 and stderr<=0.005`. `n=20000 stderr=0.0032…0.0035` passes.

Workflows still setting 6,000 (scanned by the audit):

| File | Setting |
|---|---|
| `4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml` | `SH_N_SIMULATIONS: "6000"` |
| `hb0fdf6eb0eb30b7d__savehumanity_live_cycle__sh3210d634.yml` | `SH_N_SIMULATIONS: "6000"` |
| `h4f5a488e23a__daily_pipeline.yml` | `SIMS="${SIMS:-6000}"` (default) |
| `sh-c1e62bc3_cycle__shc1e62bc3.yml` | `--n-sims 6000` |

The frozen kalshi4 prereg (`strategies/prereg_sh726d6842/prereg_kalshi4_726d6842__v1.json`) does **not** pin a simulation count. The 6,000 value lives only in workflow environment settings. The gate semantics (`sims >= min_simulations and stderr <= max`) are part of the frozen gate set, and `Config.min_simulations` is 10,000.

Feasibility of the stderr limit (`sqrt(p(1-p)/n) <= 0.005`):

| n_sims | Passing p range | Meets 10,000 floor |
|---:|---|:---:|
| 6,000 | p ≤ 0.184 or p ≥ 0.816 | no |
| 10,000 | all p | yes |
| 20,000 | all p | yes |

Accuracy is not the problem. For one game (AUR-EMP, id 1 vs id 53), estimator B moved from 0.512811 (20,000) to 0.512994 (6,000), and the final probability moved from 0.573452 to 0.573498. The gate is the problem, not the estimate.

## 3. Counterfactual (decision impact)

Method: for each signal whose only `SAMPLE_MC` failure is the sample floor, add one pass and recompute the fraction against the 0.75 rule. Hard gates (PROVENANCE, RISK_LIMITS) are checked as they stand. This is an **upper bound** on flips, because it ignores all other gates.

| Group | Count | Result |
|---|---:|---|
| n=6,000 signals, `SAMPLE_MC` failed | 50 | — |
| …already BET (≥75%, 8–9/10 passes) | 7 | Still BET with SAMPLE passing. No change. |
| …REJECT at 8/10 | 1 | Already ≥75% — rejected by a hard gate. No change. |
| …REJECT at 7/10 → would reach 8/10 | 6 | Blocked by a hard gate (PROVENANCE ×2, RISK_LIMITS ×4). **No flip.** |
| …REJECT at ≤6/10 | 36 | Stays below 75% even with SAMPLE passing. No flip. |

Upper-bound decision flips: **0**.

The seven BET signals that came from 6,000-simulation runs remain BET under a corrected gate. Their pass fraction only rises if SAMPLE passes.
Stored values: 7 BET (5 at 0.80, 2 at 0.90 pass fraction), 1 REJECT at 0.80 (hard gate), 6 REJECT at 0.70, 36 REJECT at ≤0.60.

## 4. Related finding: #277 is partly stale

- The **pipeline insert** is already idempotent. `pipeline.py` skips exact numeric re-insertions (sh292edc48, merged round 2). The regression test `test_pipeline_seed_rerun_is_idempotent_sh292edc48` passes on this branch.
- The **legacy rows** remain in the canonical DB: 4 exact-duplicate groups of 13 rows each, **48 redundant rows** (ids 1–52, all written before 2026-12-26 21:21Z). The 2026-12-29 cycle (ids 53–56) produced distinct values.
- Removing the legacy rows is a **copy-only migration** under #293 and is not done here. Historical rows are preserved on purpose.

Recommendation for #277: close the insert-side defect (fixed and tested) and keep the legacy-row item open under #293.

## 5. Options (owner decision required — not implemented)

| Option | What changes | Pros | Cons |
|---|---|---|---|
| **A (recommended)** | Set workflow simulation count to 20,000 (≥ `min_simulations`) in the canonical and kalshi4 cycles, and record the change as a new strategy version. Keep the old version's outputs as-is. | Gate means what it says. Restores 10/10 feasibility. Keeps the audit trail. | Changes the simulation input for live demo cycles. Runtime is about 3.3× longer. Needs owner sign-off. |
| B | Keep 6,000 and lower `min_simulations` (or drop SAMPLE_MC) in a new gate-set version. | No runtime change. | Weakens a gate. Requires explicit owner acceptance and a new version recorded in the gate set. |
| C | Status quo, documented. | No change risk while #182 is open. | Gate is a non-binding constant for 6,000 rows. Pass-rate statistics stay confounded. |

Autonomous choice for this session: **C (document) now, A as the proposed next version.** Changing the simulation count changes the inputs to live demo cycles. Open incident #182 (demo-side orders not fully reconciled) makes that a risky change to make inside an audit session. The defect has zero stored decision impact, so waiting costs nothing measurable. Option A is the proposal for the next cycle, after the #182 reconciliation pre-flight.

## 6. Limits of this audit

- Read-only on the committed DB snapshot. It does not see Actions-only data that has not been committed.
- The counterfactual uses stored gate verdicts only. It does not re-run the simulator at 20,000 for the 50 rows. A re-run would need Actions egress or a rebuilt seed DB.
- The sandbox egress allowlist (GitHub, npm, PyPI only) blocks Kalshi, ESPN, NBA, and NWS. No new market or game data was collected in this session. No orders were placed. No credentials were read.
- Strict xfail `test_workflow_sim_counts_meet_sample_floor` will flip to an error when the owner's fix lands. Remove its marker then.

## 7. Reproduce

```
python -m savehumanity.sim_count_gate_audit__shbc8c50cf   # writes the JSON
python -m pytest tests/test_sim_count_gate_audit__shbc8c50cf.py -q
```
