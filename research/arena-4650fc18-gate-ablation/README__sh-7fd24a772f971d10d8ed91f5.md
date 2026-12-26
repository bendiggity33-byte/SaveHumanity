# Arena 4650fc18 — paper-only gate ablation research pack

## Scope and ownership

Session: `arena/4650fc18-savehumanity`  
Branch: `arena/4650fc18-savehumanity`  
GitHub coordination: issue #18 (claimed by this session)

This pack is deliberately isolated from the canonical `savehumanity/` package,
shared SQLite database, dashboard, reports, workflows, registry, and master
links. It has no Kalshi credentials, network client, order path, or write path
to the canonical database. It is a research harness, not an executable trading
strategy.

## Current verified result

The read-only adapter inspected `data/savehumanity.db` and found:

- 177 signal records and 10 records linked to trades;
- **0 actual settled picks with verified outcomes**;
- 1 closed/early-exit row without a verified outcome;
- 1 recorded PnL value without an actual settled pick;
- 88 synthetic/seed-labelled records.

Therefore the result is **INSUFFICIENT_SAMPLE**. No gate was removed in a live
policy, no threshold was changed, and no performance ranking is promoted. The
100-settled-pick requirement in issue #18 has not been met.

## Evidence files

- [Detailed Markdown report](gate_ablation_report__sh-66b9ad5583ff2e16f7318f1a.md)
- [Complete JSON result and row-level decision audit](gate_ablation_result__sh-9fd297b77109ba09212b095c.json)
- [Research-only frozen pre-registration](gate_ablation_preregistration__sh-d9eb8b28de232e85153bc3a0.json)
- [Read-only DEMO authentication report](AUTH_CHECK__sh-985c8cfad2963bb1a15afaa4.md)
- [Sanitized authentication result](auth_result__sh-762b177ef650b6395904098d.json)

The JSON audit includes every input record's baseline decision, gate evidence,
and each non-hard single-gate counterfactual. The pre-registration is explicitly
`RESEARCH_ONLY_NOT_EXECUTABLE`; its input hash matches the JSON result.

## Reproduce offline

From the repository root, with the requirements installed in a virtualenv:

```bash
.venv/bin/python -m pytest tests/test_gate_ablation__sh_b9d60c0abb6ac3558f6b7414.py -q
.venv/bin/python arena_4650fc18/gate_ablation__sh_bcdd8bbdd69a1f699fa10976.py \
  --db data/savehumanity.db \
  --output-dir research/arena-4650fc18-gate-ablation
```

A JSON or JSONL input can be supplied with `--input` instead of `--db`.
Synthetic fixtures in the tests are regression inputs only and are never
represented as live performance.

## Safety and interpretation rules

1. `outcome_verified` and `settled_pick` are separate evidence classes.
2. A closed early exit with PnL but no verified outcome is not a settled pick.
3. NO-side outcomes are inverted exactly once; probabilities are side
   probabilities, not implicitly home probabilities.
4. PROVENANCE and RISK_LIMITS cannot be ablated.
5. Chronological folds exclude missing timestamps and never train on test rows.
6. Decision log-loss is a counterfactual calibration metric, not realized PnL.
7. Counterfactual PnL uses approximate fees unless verified recorded PnL exists.
8. Any executable threshold change requires a new strategy ID and a newly frozen
   pre-registration. Nothing is auto-applied.

## Limitations for manual review

- The canonical database does not currently contain enough verified settled
  picks for the requested ablation conclusion.
- The repository contains multiple gate taxonomies (`validation.py`,
  `gates.py`, and configuration JSON). They must be reconciled before comparing
  labels across implementations; this pack does not silently merge them.
- The canonical adapter conservatively derives outcomes only for verified
  finals with explicit moneyline/total semantics. Player props and ambiguous
  market titles remain unresolved rather than guessed.
- Fees are approximate unless verified fill data is supplied. Spread, slippage,
  and actual executable size can change paper results.
- The pre-existing registry-freshness test failure and other agents' claimed
  scopes were not modified by this task.
- A separate isolated Actions probe successfully authenticated to Kalshi DEMO
  with zero orders; see the authentication report above. This does not authorize
  any order or establish market provenance.
- Any future demo order placement remains a separate read-only-first, gated task.

## Questions for the next cycle

1. How can the official settlement feed produce at least 100 verified settled
   picks without mixing synthetic and live records?
2. Which gate taxonomy is canonical, and how will old frozen IDs remain
   reproducible during reconciliation?
3. Do ablation effects replicate across sports, event types, and at least two
   chronological folds after fees and spread are measured?
4. What minimum sample and uncertainty interval are required before a new
   strategy ID can be proposed for execution?
