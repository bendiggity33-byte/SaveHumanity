# Simulation deduplication migration — copy-only checkpoint

Session: `arena/e7cf33b9-savehumanity`  
GitHub claim: #293  
Related defect: #277  
Complementary work: PR #285 / claim #275 (future duplicate-insert guards)

## Result

A read-only inspection of `data/savehumanity.db` found:

- 52 `simulations` rows across 4 game IDs.
- 48 rows above one current row per game.
- No NULL/blank game IDs and no conflicting numeric model payloads.
- Notes/provenance metadata varies between runs; all variants are preserved.

The migration was run only against a new SQLite backup copy. It retained the
latest `(ts, id)` row per game and archived every original row before deletion.
The resulting copy has **4 current rows and 52 initial archive events**.
Independent read-only verification returned `ok: true`. The impact report also
returned `ok: true`: 52 source rows became 4 current rows (48 duplicate rows
removed from the current view), all 52 initial archive events remain, and every
retained numeric model payload matches a source payload. See
`simulation_dedup_impact.json`.

- Source SHA-256 before/after:
  `e98d3e7b5874d07911b81fe5ed01423148b0f5233d45c801573f9666fcbfea92`.
- Migrated-copy SHA-256:
  `1d127163d65fc12a3ad18e303a4bc4a8def587b612a755eed8e58e3989657c61`.
- The migrated DB and its temporary path are intentionally **not committed**;
  regenerate them with the command below rather than treating the temporary
  copy as durable storage.

## Implementation

`savehumanity/simulation_dedup__sh_e7cf33b9.py` provides:

- SQLite `mode=ro` source access and backup-API copy creation; in-place and
  overwrite operations are refused.
- A `simulations_archive` table with a separate archive-event ID, so the same
  original row can be archived again after a later replacement.
- Deterministic latest-row selection and numeric-payload conflict refusal.
- An archive-on-replace trigger for future inserts, preventing duplicate
  current rows even before the canonical pipeline is converted to an upsert.
- A database manifest plus optional external JSON manifest containing counts,
  policy, retained IDs, and row hashes.
- `inspect`, `migrate`, and `verify` CLI commands.

Initial archive rows have source-row hashes. Rows archived later by the SQLite
trigger have `source_row_sha256 = NULL`, because the trigger cannot call the
Python hash function; their original column values are still preserved.

## Reproduce safely

Use a new output path (the command deliberately refuses overwrites):

```bash
.venv/bin/python -m savehumanity.simulation_dedup__sh_e7cf33b9 inspect \
  --db data/savehumanity.db
.venv/bin/python -m savehumanity.simulation_dedup__sh_e7cf33b9 migrate \
  --source data/savehumanity.db \
  --output /tmp/savehumanity-sim-migrated.db \
  --manifest /tmp/savehumanity-sim-manifest.json
.venv/bin/python -m savehumanity.simulation_dedup__sh_e7cf33b9 verify \
  --source data/savehumanity.db \
  --migrated /tmp/savehumanity-sim-migrated.db
```

## Boundaries and next action

- No canonical pipeline, schema, workflow, report, or DB file was edited.
- No Kalshi request, credential use, order, settlement, or live mode occurred.
- This is a data-integrity remediation, not evidence of strategy ROI. The
  canonical DB still has zero verified settlements/games for outcome tuning.
- Integration owner must review the trigger and schema migration, test it
  against the PR #285 future-insert guard, and only then apply it to a
  deliberately backed-up deployment copy. Do not blindly apply it to the
  canonical DB while incident #182/reconciliation is unresolved.
