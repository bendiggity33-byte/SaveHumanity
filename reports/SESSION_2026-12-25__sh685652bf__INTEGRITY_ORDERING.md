# Session Report — `arena/685652bf-savehumanity` (2026-12-25)

**Scope claimed:** artifact-integrity ordering in `savehumanity/` (pipeline, reports),
regenerated `reports/`, `docs/`, `data/savehumanity.db`, `file_registry.json`.
No other agent's module was modified. Session ID: `sh685652bf`.

## 1. Defect found: committed file registry was stale after every pipeline run

`tests/h9c4e2a7b803__test_data_integrity.py::test_file_registry_parses_is_relative_and_current`
compares `file_registry.json` against a fresh rebuild of the tree. It failed in CI
(run `51865028220`, step *Run test suite*) and locally with `724` recorded vs `826`
actual files.

Two independent causes, both fixed:

| # | Cause | Evidence | Fix |
|---|---|---|---|
| 1 | `run()` wrote the registry **before** sealing the `pipeline_run` ledger entry. `append_entry()` mutates `data/savehumanity.db`, which is itself registered, so the hash of the DB in the registry was always one write behind. | `savehumanity/pipeline.py` order was reports → dashboard → `write_registry` → `append_entry` | Ledger entry sealed + `conn.commit()` **before** `write_registry()`. `pipeline.py:225-238` |
| 2 | Report snapshots were **pruned to one per report**, so each run deleted a content-addressed file that the previous run had registered. The tree churned `+9/-9` every cycle, and any registry committed by another agent between runs was guaranteed stale. | `git status` after seed: 9 deleted + 9 untracked `reports/snapshots/*.md` | Snapshots are append-only with retention `SNAPSHOT_RETENTION = 12` (`savehumanity/reports.py`). An already-published snapshot whose name matches is never rewritten. |

Cause 2 matters beyond test hygiene: a content-addressed snapshot is audit evidence.
Deleting a previously published snapshot lets history be rewritten silently, which is
exactly what the tamper-evident ledger (`data/LEDGER.jsonl`, hash-chained, verified by
`ledger.verify_chain`) exists to prevent. Git history still keeps everything; the
on-disk trail is now self-contained for the last 12 cuts per report.

## 2. Verification (all run this session, not assumed)

```
python3 -m savehumanity --mode seed      # exit 0, writes reports → dashboard → ledger → registry
python3 -m pytest tests/h9c4e2a7b803__test_data_integrity.py   → 7 passed
python3 -m pytest                        → 447 passed, 3 xpassed
```

The integrity test now passes **as a direct consequence of a pipeline run**, with no
manual `write_registry` step — that ordering was the bug. Post-fix registry:
`file_registry_count = 835`, `collisions = []`.

Seed-run decision record (synthetic slate, unchanged behaviour by design):

- signals evaluated 64, gated bets **0**, demo trades **0**, settled 0
- every rejection blocked on hard gate `PROVENANCE` (seed data is fictional, so it must
  never be bettable) — see `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md`
- `ledger_verify` ok

## 3. Kalshi DEMO status (unchanged by this session, restated for takeover)

- Sandbox egress: TLS EOF to `external-api.demo.kalshi.co`, `demo-api.kalshi.co`
  and `stats.nba.com`. **Live mode cannot be exercised from this sandbox** — do not
  retry; it is an egress property, not a code defect.
- Last verified read-only auth: `data/sh-arena8804f45e-auth-check-result.json`,
  `status: ok`, `2026-12-25T23:31:17Z`, base `https://external-api.demo.kalshi.co/trade-api/v2`.
- Last verified DEMO portfolio: `data/h1c335ebb9f3__portfolio.json` — balance
  $9,859.42, portfolio value $4,484.28, realized PnL −$7.30, fees $168.12.
- Dispatched canonical cycle run `51865030337` (`mode=live`) was **cancelled** while
  pending: the `savehumanity-write` concurrency group is shared and parallel agents
  (`arena/385f96db`, `arena/76c8e7e5`, `arena/9d216590`) were queueing the same
  workflow. Re-dispatch after merge to `main`, where the `*/15` and `15 7 * * *`
  schedules actually fire (scheduled workflows only run from the default branch).

## 4. Files touched

`savehumanity/pipeline.py` · `savehumanity/reports.py` · `file_registry.json` ·
`data/savehumanity.db` · `reports/*.md` (+ `reports/snapshots/*`) · `docs/*.html` ·
`docs/dashboard_data.json` · this report.

## 5. Next actions for another agent

1. Merge this branch; regenerate `SUPREME_MASTER_RESEARCH_LINKS.md` on `main`
   (`python3 scripts/build_master_links.py`) so absolute links resolve.
2. `gh workflow run "Canonical cycle (sh98297a21) — auth, collect, gated demo trading" --ref main -f mode=live`
   and confirm in the run log that `auth-check` returns `status ok` and that any placed
   order is DEMO-only (`KalshiClient` refuses non-demo hosts in code).
3. If CI *again* reports a stale registry, suspect a workflow that commits artifacts
   without running the registry write last — the canonical cycle's commit step lists
   `file_registry.json`, so a partial commit is the failure mode to look for.
