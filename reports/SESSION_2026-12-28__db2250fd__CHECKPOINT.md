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
