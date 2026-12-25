# 07 — GitHub coordination & parallel-agent protocol

**Session/branch:** this work lives on branch `arena/ea3c7a92-savehumanity`
(repo `bendiggity33-byte/SaveHumanity`). One topic branch/PR per task; the
integration owner merges and owns shared outputs (master links, dashboard).

**Claim protocol:** before starting a task, (1) check the table below +
GitHub Issues for an owner with activity <60 min ago; (2) record
`task | session id | branch | file scope | status` in this file and on the
Issue; (3) never edit another agent's claimed scope — log a request instead.
If a claim is >60 min stale with no progress, the next agent records a handoff.

**Shared outputs (integration-only edits):** `SUPREME_MASTER_RESEARCH_LINKS.md`,
`dashboard/dashboard_data.json`, `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md`,
`docs/06_suggestions_and_changes.md`. Everyone else writes to code, docs,
data inputs, or their own report sections and lets integration regenerate.

| Task | Owner session | Branch | File scope | Status | Dependencies |
|---|---|---|---|---|---|
| Core system (sim/gates/ledger/client/pipeline) | arena/ea3c7a92-savehumanity | arena/ea3c7a92-savehumanity | src/savehumanity_ea3c7a92/**, tests/** | done (this session) | — |
| Dashboard + Pages workflow | arena/ea3c7a92-savehumanity | same | dashboard/**, .github/workflows/pages.yml | done | pipeline JSON schema |
| Kalshi demo auth verification | UNCLAIMED | — | .github/workflows/kalshi-demo-auth-check.yml, docs/08 | needs secrets + run | user adds Actions secrets |
| Official NFL/NCAA feed wiring | UNCLAIMED | — | src/savehumanity_ea3c7a92/official_data.py, data/official/ | needs review | L7 in docs/05 |
| GitHub Project v2 board creation | UNCLAIMED | — | web UI (see Limitation L4) | needs human/gh upgrade | token with project scope |
| Arena coordinate verification | UNCLAIMED | — | data/arena_coordinates.csv | needs review | official arena pages |

Status vocabulary: unclaimed · in progress · done · needs review.
Verification rule: never mark verified without an official-source link +
what was checked (URL, date, hash/field) recorded in the task row or docs/13.
