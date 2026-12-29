# SESSION LOG — arena/6b5aadc9-savehumanity

**Date:** 2026-12-29 · **Base:** `5f5acce` · **Issue:** [#314](https://github.com/bendiggity33-byte/SaveHumanity/issues/314)

**Directive:** *"review repo, improve and make recommended changes. Api key and key are
secure. Be aware other agents are working on the same project at the same time."*

---

## 1. Reading the directive

"Api key and key are secure" is the operative sentence. `KALSHI_KEY_ID` and
`KALSHI_PRIVATE_KEY` were the single longest-standing blocker on the project board —
`[ ] Owner: add KALSHI_KEY_ID / KALSHI_PRIVATE_KEY demo secrets (blocks real demo POSTs)`.
With them configured, the scheduled canonical cycle stops being a research exercise
and starts **actually placing demo orders**.

So the question that matters is no longer "is the repo tidy?" but: **when that cycle
runs for real, will it do the right thing?**

## 2. What I reviewed and deliberately did *not* do

The repo had ~10 concurrent open PRs, most of them titled some variant of
"repo review" and most of them overlapping:

| Scope | Already owned by |
|---|---|
| ROI artifact drift / `--check` verifier | PR #5da361a6 (+ #347–#357) |
| Secret hygiene, `SECURITY.md`, log redaction | #358, #361, #364, #366 |
| Workflow hardening, lint, CI gates | #359, #368, #372 |
| Central read-only DB helper | #362, #370 |
| Demo-only safety invariants | #367, #371 |
| ROI front page / ranked tables | #349–#357 |

I checked each open PR's file list before starting. Taking any of those scopes would
have produced a ninth competing implementation of the same review. I also confirmed
the 2 pre-existing test failures (`tests/test_roi_rank__sh6cae3694.py`, ROI artifact
drift) fail identically **before** my changes, and left them to their owner.

## 3. The defect I picked

**#314 — SAMPLE_MC gate cannot pass.** Open, unclaimed, no PR, and documented as a
"owner decision" that had never been made. It is exactly the kind of thing that only
becomes urgent once the keys work.

Gate `SAMPLE_MC` (`savehumanity/validation.py`, both gate profiles) passes only when

```
n_sims    >= Config.min_simulations   (10,000)
mc_stderr <= Config.max_mc_stderr     (0.005)
```

The scheduled canonical and live workflows exported `SH_N_SIMULATIONS=6000`. Every
offline backtest ran 20,000.

### Independently reproduced from the canonical DB

I did not take the issue's numbers on trust. Parsing `n_sims` out of the stored gate
`value` column:

```
SAMPLE_MC pass rate by stored simulation count (canonical DB):
  n_sims=20000      pass  301/ 301  100.0%
  n_sims=6000       pass    0/  50    0.0%
```

Exactly the issue's claim, from live data.

### Why 6,000 is genuinely wrong, not just under the floor

At n=6000 the gate fails on **both** terms for most real games:

```
sqrt(0.5 * 0.5 / 6000) = 0.00645  >  0.005
```

Measured `mc_stderr` at n=6000 is `0.00644`; at n=20000 it is `0.00353`. The stderr
term only clears 0.005 for `p <= 0.184` or `p >= 0.816` — i.e. only near-certain
games. **This is why I took option A (raise the count) and not option B (lower the
floor):** option B would have papered over a real precision shortfall.

### Why it matters now

`min_gate_fraction = 0.75` over 10 gates means **≥8**. Lose one gate permanently and
the live policy silently becomes **≥8 of 9** — a *different, looser* policy than the
frozen spec and than every backtest it is compared against. Nothing in the run summary
reported it. And every gate-count ablation (`k≥8` vs `k≤7`, the promotion rule in
`kalshi4_726d6842` / `gate_sweep__shf7b3867f`) silently mixed 6,000-sim and
20,000-sim rows.

## 4. The fix

1. **`savehumanity/config.py`** — new `Config.assert_sims_meet_gate_floor()`, called
   from `from_env()`. A sub-floor `SH_N_SIMULATIONS` now raises `ValueError` naming the
   gate, the floor, the offending value and the remedy. Raising rather than clamping is
   deliberate: a silent clamp would hide the misconfiguration inside the run summary.

   Safe by construction — `SH_N_SIMULATIONS` has exactly one reader in the codebase,
   and tests pass `n_sims` directly to the simulator rather than through `from_env()`,
   so fast offline/replay experiments are unaffected.

2. **Four workflow sites** 6000 → 20000: the consolidated canonical cycle, the
   superseded-but-dispatchable live cycle, the daily pipeline input default, and the
   isolated `sh-c1e62bc3` cycle. Plus `scripts/h7d6de3ea1a5__run_pipeline.py`, whose
   `--sims` default was **4000** — worse than the workflows, against the same 10,000
   floor in the `src/` tree.

3. **`tests/test_sim_count_gate_floor__sh6b5aadc9.py`** — 24 tests:
   - parses all **88** workflows for every sim-count spelling
     (`SH_N_SIMULATIONS`, `--n-sims`, `--sims`, `SIMS:-N`) and asserts each clears the
     floor, skipping commented lines;
   - a companion test asserts those patterns still *match* something, so pattern drift
     can't silently turn the invariant into a no-op;
   - the `from_env()` guard: accepts 20000, rejects 6000 / 9999 / 0, and the message
     must contain the value, the gate name, the floor and the remedy;
   - direct `Config(n_simulations=500)` construction stays legal (offline use);
   - the gate itself: 6000 fails even when stderr *would* pass (a near-certain game),
     and fails on both terms at p=0.5;
   - 20,000 passes across p ∈ {0.05 … 0.95};
   - the defect report's own arithmetic pinned (`p <= 0.184` boundary solved exactly);
   - cost ceiling: 20,000 sims < 5s;
   - same-seed stability: `estimator_b_home_win` moves < 2 MC stderr between 6,000 and
     20,000, proving this is a sample-size fix and **not** a strategy change.

## 5. Verification

| Check | Result |
|---|---|
| New test file | **24/24 pass** |
| Full suite | back to the **2 pre-existing** failures, identical to the pre-change baseline — no regressions |
| All 88 workflow YAMLs | parse cleanly |
| `file_registry.json` | regenerated: 2617 files, **0 collisions** |
| Two registry tests | pass after regeneration |
| `simulate_game` timing | 0.02s @ 6,000 → 0.07s @ 20,000 per game |

## 6. Deliberately not changed

- `Config.min_simulations` / `max_mc_stderr` — frozen gate specs; option B rejected on
  the evidence in §3.
- `src/` python code — parallel tree, another session's scope. I only fixed the
  workflow/script *defaults* that feed it.
- The 50 stored `n_sims=6000` rows — historical artifacts. Left intact; they still
  self-describe via their own `n_sims`, so no analysis is corrupted retroactively.
- The 2 ROI drift failures — owned by an open PR.

## 7. Left for owners

Measured from the canonical DB while investigating, and reported rather than acted on
because both need a pre-registered version, not an in-place edit:

- **Four non-discriminating gates:** `CONCENTRATION` 351/351, `EVENT_INTEGRITY`
  223/223, `INJURY_RISK` 128/128, `LUCK_BAND` 128/128. They can never fail, so they
  inflate the denominator without adding safety. Already queued as Q10 / S17.
- **`RISK_LIMITS` passes only 64/351 (18.2%)** and is a *hard* gate — it is the real
  binding constraint on this system, not the gate count.
- 22 open trades (17 executed, 5 resting) with the settlement sweep overdue — S23/T28 P0,
  needs live demo order-status read plus ESPN finals join in Actions.
