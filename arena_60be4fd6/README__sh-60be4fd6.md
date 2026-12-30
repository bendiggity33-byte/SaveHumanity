# Session 60be4fd6 — isolated read-only integrity audit

**Branch:** `arena/60be4fd6-savehumanity`
**Coordination:** [GitHub Issue #209](https://github.com/bendiggity33-byte/SaveHumanity/issues/209)
**Mode:** Kalshi DEMO research only; this package places no orders and makes no API calls.

## Purpose

The canonical repository already contains the simulation, gate, ledger, and dashboard systems. This session adds a non-overlapping, read-only audit of the stored evidence so an integration owner can review execution and research integrity without risking another agent's files.

The analyzer checks:

- open/resting records without confirmed fill evidence, past event dates, passed/missing close times, and unverified finals;
- trade-to-signal consistency and duplicate exchange order IDs;
- exact ten-gate profiles, the 75% floor, applicable hard gates, and v2 1-unit staking;
- missing simulation evidence and repeated evaluations without a `run_id`;
- pre-registration hashes, first-freeze evidence, and overwritten row timestamps;
- market/tick freshness, traded-ticker tick coverage, settlement arithmetic, and small-sample ranking warnings.

It emits Markdown and JSON with every stored trade's entry/exit reasoning, descriptive realized rankings, event-type diagnostics, gate-failure rankings, suggestions for owner review, open questions, and a **Flagged for Review** section.

## Run

From the repository root, with the runtime dependencies installed:

```bash
python -m savehumanity.arena_60be4fd6 \
  --db data/savehumanity.db \
  --out arena_60be4fd6/reports
```

For a reproducible historical snapshot:

```bash
python -m savehumanity.arena_60be4fd6 \
  --db data/savehumanity.db \
  --out arena_60be4fd6/reports \
  --now 2026-12-28T00:40:00Z
```

The CLI opens SQLite with `mode=ro` and `PRAGMA query_only=ON`, hashes the source before and after the run, and refuses to publish if the hash changes. Output filenames contain the session identifier and a content digest; they are Windows-safe.

## Owned files

- `savehumanity/arena_60be4fd6/`
- `tests/test_arena_60be4fd6__audit.py`
- `arena_60be4fd6/`

No canonical `savehumanity/*.py`, `data/`, `reports/`, `docs/`, workflows, `file_registry.json`, or master-links file is modified by this session. Suggested canonical changes are listed in the generated report for the designated owners.

## Final session artifacts

- [Read-only integrity audit (Markdown)](reports/INTEGRITY_AUDIT__sh-60be4fd6__9d0a5d3ebae610f7.md)
- [Machine-readable audit evidence (JSON)](reports/INTEGRITY_AUDIT__sh-60be4fd6__9d0a5d3ebae610f7.json)
- [Read-only connectivity probe](reports/connection_probe__sh-60be4fd6.json)
- [Disposable-copy acceptance evidence](reports/DISPOSABLE_COPY_ACCEPTANCE__sh-60be4fd6__c17d190b5fda4a4b.json)
- [Proposed registry entries (not applied)](reports/REGISTRY_INTEGRATION_PROPOSAL__sh-60be4fd6__7fed137c80689de5.json)
- [Independent read-only verification (28 checks)](reports/INDEPENDENT_VERIFICATION__sh-60be4fd6__78a3171bce863f0c.json)
- [REJECT-signal review (37 rows; no confirmed defect)](reports/REJECT_REVIEW__sh-60be4fd6__2af54e8789c3017d.md)
- [Limitations and integration log](LIMITATIONS__sh-60be4fd6.md)

## Verification

```bash
python -m pytest -o addopts='' -q tests/test_arena_60be4fd6__audit.py
```

The isolated tests use in-memory or temporary databases and cover unconfirmed fills, past events, stale closes, gate floors, v2 staking, legacy staking segmentation, settlement verification/PnL and missing evidence, pre-registration timestamp semantics, side-aware duplicate/run attribution, dead-book and time-field coverage, report content, disposable-copy/source-hash preservation, and read-only write rejection.

## Connectivity and integration

See [LIMITATIONS__sh-60be4fd6.md](LIMITATIONS__sh-60be4fd6.md) for the read-only connectivity probe and the shared-registry integration request. No credentials were read or printed, and no authenticated balance check or order was attempted.
