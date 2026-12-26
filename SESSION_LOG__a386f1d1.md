# Session log — arena/a386f1d1-savehumanity (canonical gate taxonomy)

**Branch:** `arena/a386f1d1-savehumanity` (base `1a4b0e7ed507b9cd45d8b3d3ba576dcb1311bed7` of `main`)
**Claim:** [Issue #95](https://github.com/bendiggity33-byte/SaveHumanity/issues/95)
**Date:** 2026-12-26 UTC

## Branch-local scope

- `savehumanity/validation.py`: canonical aliases, exact sports/market execution rosters, advisory rest/travel rows, and defensive decision validation.
- `savehumanity/gates.py`: legacy context adapter emits canonical `gate_key` metadata and an explicit `legacy_context` roster.
- `config/hafa91b6a7d6__gates.json`: schema-v2 catalogue matching the code aliases and profiles; the original third taxonomy is retained under non-executable `legacy_catalogue` for audit, including `risk_reward` and `preregistration_ledger`.
- `tests/test_gate_taxonomy__a386f1d1.py`: offline regression coverage.

The standalone `legacy_context` roster is retained for compatibility but is **not** an executable `BET` profile. Only the exact sports or market-slate roster can authorize `decision_from_gates()` to return `BET`. The 75% threshold and configured hard gates are unchanged.

## Decision safeguards

- Advisory rows are visible in the result but do not change the weighted numerator or denominator.
- Exactly ten weighted rows and ten distinct canonical keys in an executable profile are required.
- Unknown rosters, duplicate keys, contradictory `gate_name`/`gate_key` metadata, invalid advisory rows, and non-boolean/non-0/1 pass flags reject the decision.
- The 8/10 boundary passes when both hard gates pass; 7/10 rejects.

## Verification

- Focused suites: 41 tests passed (`test_gate_taxonomy__a386f1d1.py`, `test_gates_staking_kalshi.py`, `test_canonical_safety_66858f31.py`).
- Full `tests/` suite excluding the known registry-freshness test: exit 0.
- `compileall`, JSON alias/catalogue checks, and `git diff --check`: passed.
- No database writes, registry regeneration, market request, order, or trade occurred.

## Read-only Kalshi demo authentication

- Workflow `kalshi-auth-check.yml`, run [52010198834](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52010198834), completed successfully on this branch. A duplicate dispatch, run 52010214481, also completed successfully.
- The workflow's checked-in steps are read-only exchange/status and portfolio/balance GETs. The Actions log archive could not be downloaded from this sandbox (EOF), so this records the run conclusion, not an invented response body.
- `gh secret list` remained forbidden (HTTP 403); no credentials were read or printed.

## Integration limits / flagged review

- The DB still has `UNIQUE(signal_id, gate_name)` and no `gate_key` column; signal inserts still persist only `gate_name`. A migration and report/provenance integration remain with the integration owner.
- `file_registry.json` was deliberately not regenerated under this issue. The registry-freshness test remains the known unrelated baseline failure.
- Report-wide synthetic provenance and mock/local trade-row execution defaults were handed off on issue #88; they were not changed here. The README's legacy gate table also remains for integration review rather than being silently rewritten as a shared document.
- Official NBA CDN scoreboard/box-score JSON was reachable only through the web fetch tool; direct sandbox egress failed. This does not verify season-long player/team statistics or authorize a provenance change. Existing CDN/provenance claims remain separate.
- The source-probe script contains order-endpoint POST probes and was not run. It must be made read-only before any dispatch; see issue #97.
