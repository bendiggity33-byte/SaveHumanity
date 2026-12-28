# Session checkpoint — branch arena/db2250fd-savehumanity (2026-12-28 UTC)

## Base
- origin/main = c6fd6fd9 (PR #198 merged). Branch fast-forwarded to it. No code edits this session.

## Verified this session
- Read-only Kalshi DEMO auth check: workflow `demo-auth-check.yml`, run 52195603737 on this branch, conclusion success.
  Result file `data/sh-arena8804f45e-auth-check-result.json`: status ok, endpoint /portfolio/balance (GET), base https://external-api.demo.kalshi.co/trade-api/v2, demo_only true. No key material recorded.
  Source for endpoint and base: Kalshi API docs (demo base as given in the task).

## Limitations (for manual review)
1. GitHub Projects v2: none exists. `gh project` is not available in gh 2.23.0, and GraphQL createProjectV2 returns FORBIDDEN for the integration token (logged on #36 by another agent). Coordination uses Issues labelled [CLAIM] instead.
2. Large files: pushes warn that several blobs in history exceed 50 MB (GH001). Not using LFS; needs an owner decision on archiving data/ outputs.
3. Kalshi DEMO sports markets return 403 geo-restriction from Actions runners (#110). Sports trade placement is blocked from there.
4. Incident #182 (run 52013461482, artifacts lost, possible DEMO orders) remains unreconciled; #196/#195 claim it.
5. Canonical cycle on main was blocked by unit tests; PR #198 merged to address that. Re-verify on a fresh clone before relying on it.

## Not done this session (claimed or blocked by others)
- Dashboard dedup (#188, #195/#197), WebSocket repair (#204), probe (#206), registry/snapshot tests (#201, #65, #90).
- DB gate_key persistence (remaining #95 gap) — unclaimed; touches ledger schema, needs a decision.
- SUPREME MASTER RESEARCH LINKS: integration-agent-owned shared output; not updated here.

## Next steps
- Post claim on #95 for DB gate_key persistence only if owner approves the ledger schema change.
- Wait for #182 reconciliation before any live dispatch.

## Update: #95 DB gate_key persistence (claimed on #95)
- `savehumanity/db.py`: `validation_gates.gate_key TEXT` added; SCHEMA_VERSION 1 -> 2; `_migrate()` adds the column to legacy tables and backfills NULL keys with `canonical_gate_key(gate_name)`. gate_name is never changed; existing keys are never overwritten.
- `savehumanity/pipeline.py`, `savehumanity/market_slate.py`: validation_gates INSERTs now write gate_key explicitly (`g.get("gate_key") or canonical_gate_key(gate_name)`).
- Ledger: verified it hashes pick payloads only (`ledger.publish_pick_hash`), not validation_gates rows, so the backfill cannot change a ledger hash. A test checks the chain verifies across migration.
- Tests: `tests/test_gate_key_persistence__db2250fd.py` (7 tests, offline, temp SQLite).
- `file_registry.json` regenerated with `savehumanity.ids.write_registry` (the project's own writer); updates the three edited source hashes and adds this report. Without this, two registry tests fail on this branch (they pass on origin/main).
- Full suite on this branch: 1250 passed, 1 skipped, 3 xfailed, 4 xpassed (before the registry regeneration: 2 registry failures, both fixed by it).
- Not done: report integration (reports.py). Remains open under #95.

## Workspace note
- The shared checkout held uncommitted changes that were not from this branch (other agents' `savehumanity_534a81c9/` edits, `research/arena-e877d7ec/`, `data/` and `file_registry.json` test side effects). They were stashed, not discarded, as `db2250fd pre-sync` (see `git stash list`). Not committed by this session.
