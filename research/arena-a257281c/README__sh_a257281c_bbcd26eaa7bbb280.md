# SUPREME MASTER RESEARCH LINKS — arena/a257281c isolated research pack

**Session:** `arena/a257281c-savehumanity`  
**Branch:** `arena/a257281c-savehumanity`  
**Base:** `6469fa141c0795a612edab093e92bb908f4bad63`  
**Claim:** [GitHub Issue #125](https://github.com/bendiggity33-byte/SaveHumanity/issues/125)  
**Generated:** 2026-12-26 UTC

> **DEMO ONLY / OFFLINE AUDIT.** This pack reads existing evidence and writes
> research reports. It does not authenticate to Kalshi, place an order, access
> credentials, or execute a real-money trade. It is not the canonical trading
> pipeline and does not modify shared dashboard, database, workflow, or master
> navigation outputs.

## Deliverables

| Resource | Link | Purpose |
|---|---|---|
| Full Trade Analysis & Strategy Research report | [TRADE_ANALYSIS_STRATEGY_RESEARCH_a257281c__sh-c556cf4def290906.md](TRADE_ANALYSIS_STRATEGY_RESEARCH_a257281c__sh-c556cf4def290906.md) | Every accepted/placed record, every projection/rejection, entry/exit reasoning, flags, rankings, gate analysis, price-time analysis, limitations, suggestions, and questions. |
| Full normalized audit JSON | [OFFLINE_RESEARCH_AUDIT_a257281c__sh-75ffe9a334681f98.json](OFFLINE_RESEARCH_AUDIT_a257281c__sh-75ffe9a334681f98.json) | Complete normalized records, untruncated reasoning, order evidence, source hashes, price series, and weather result. |
| Evidence normalization and integrity rules | [evidence__sh_a257281c_e4f3a3c0bb2e52f7.py](../../savehumanity_a257281c/evidence__sh_a257281c_e4f3a3c0bb2e52f7.py) | Read-only JSONL/SQLite ingestion, ledger joins, synthetic/demo/order/settlement classification, one-unit audit, rankings, and questions. |
| Dependency-free statistics | [statistics__sh_a257281c_b475efaa8d69d0c6.py](../../savehumanity_a257281c/statistics__sh_a257281c_b475efaa8d69d0c6.py) | Timestamp/price normalization, Pearson/regression, Wilson intervals, price-time series, and weather event studies. |
| Report renderer and CLI | [report__sh_a257281c_ce69b5d7900ff002.py](../../savehumanity_a257281c/report__sh_a257281c_ce69b5d7900ff002.py) | Offline Markdown/JSON generation; no network client is imported. |
| Regression tests | [test_research_audit_a257281c__sh_a257281c_7d133643f66ae91d.py](../../tests/test_research_audit_a257281c__sh_a257281c_7d133643f66ae91d.py) | 18 offline tests covering safety, identity, joins, and analysis rules. |

Generated report/JSON filenames use content-derived identifiers and are
Windows-safe. Source modules and tests use stable session-specific, Windows-safe
names so their imports and links remain reproducible. The standard package
markers `__init__.py` and `__main__.py` are the only non-hashed names.

Earlier content-addressed snapshots (including `...__sh-d4e2482e0b56e765.md`,
`...__sh-4a56df25d440f604.json`, and `...__sh-516893bb3625df39.md`) are retained
unchanged as superseded audit history; use the links above for current results.

## Reproduce the audit

From the repository root, with the repository requirements installed:

```bash
python -m savehumanity_a257281c \
  --ledger data/LEDGER.jsonl \
  --db data/savehumanity.db \
  --ticks data/prices/price_time_snapshots.jsonl \
  --db-weather \
  --unit-usd 10 \
  --output research/arena-a257281c/new_report.md \
  --json-output research/arena-a257281c/new_report.json
```

Use a new content-addressed output name for a new run; do not overwrite a
published audit snapshot. `--db` is always opened with SQLite `mode=ro`.
`--db-ticks` and `--db-weather` are optional streaming inputs. `--compact`
truncates wide Markdown reasoning only; the JSON retains the full text.
`--max-units` may tighten but can never exceed the 1.0-unit policy cap.

Input sources used for the published run:

- [data/LEDGER.jsonl](../../data/LEDGER.jsonl) — 8,632,511 bytes; SHA-256
  `6f430f35e8f37b6359ce307711f24e607ab172aa686c48b8905d05d34aec7851`.
- [data/savehumanity.db](../../data/savehumanity.db) — 104,603,648 bytes;
  SHA-256 `586cd7a53d8d644aa9ad6da33f5cf15dd5ac6526d27cf7c8e875821e531908f4`.
- [data/prices/price_time_snapshots.jsonl](../../data/prices/price_time_snapshots.jsonl)
  — 4,207,836 bytes; SHA-256
  `73fc170d484f514de6d8d2e5fa23560c57e2442f7f6c20d3d1b353ed66be8e06`.

## Verified findings from this input snapshot

These are **audit findings, not a claim of trading performance**. The full
reasoning and record-level evidence are in the linked report/JSON.

| Metric | Result |
|---|---:|
| Evidence records | 1,147 |
| Accepted/placed records, including flagged records | 356 |
| Projection/rejection records | 791 |
| Synthetic records excluded from realized metrics | 98 |
| Synthetic settled history (separate bucket) | 6 |
| Verified-order records | 17 |
| Realized demo-eligible records | 1 |
| Verified open demo records, not realized | 16 |
| Flagged/unverified non-synthetic trades | 330 |
| Settlements without verified order evidence | 7 |
| One-unit/stake cap flags | 68 |
| Duplicate client-order ID groups | 45 |
| Duplicate normalized record ID groups | 0 |
| Sub-cent price reviews | 1 |
| Invalid contract counts | 2 |
| Parse/read errors | 0 |
| Price-time input | 7,799 ticks in 484 `(ticker, source)` series |
| Usable verified weather revision pairs | 0 |

The single eligible record is a closed demo early exit with recorded PnL of
**-$1.25** on a **$2.50** stake (**-50% ROI**), not a final yes/no settlement.
With `n=1`, its Wilson interval and rankings are explicitly provisional. The
separate synthetic-history bucket has 6 settled records and is never included
in realized PnL, ROI, win rate, correlations, or rankings.

### Interpretation and next questions

1. Reconcile the 7 settlements lacking verified order IDs against exchange
   evidence before using them in any performance calculation.
2. Investigate the 68 cap flags, 45 duplicate-ID groups, and sub-cent price
   record; do not weaken gates to make those records tradable.
3. Keep the 16 verified open demo records separate from realized results until
   verified exits or final settlements arrive.
4. Obtain market-specific tick metadata before declaring a price grid valid or
   invalid; the audit flags sub-cent/off-grid records for review.
5. Collect provenance-complete weather revisions and actuals. The supplied
   database weather rows did not yield a usable verified revision pair, so this
   report makes no weather causal claim.
6. Determine which gate taxonomy is canonical before comparing gate pass rates
   across parallel implementations.
7. Increase the verified settled sample before promoting, pruning, or scaling a
   strategy. The report contains the full standing and data-driven question list.

## Verification performed

```text
.venv/bin/python -m pytest tests/test_research_audit_a257281c__sh_a257281c_7d133643f66ae91d.py -q
# 18 passed

.venv/bin/python -m pytest tests/ -q \
  --deselect=tests/h9c4e2a7b803__test_data_integrity.py::test_file_registry_parses_is_relative_and_current
# passed
```

The unfiltered suite additionally checks that the shared `file_registry.json`
matches every file in the tree. That shared registry is intentionally outside
this session's claimed scope, so the new isolated files are listed for the
integration agent rather than silently editing a shared output. No test or
report claim depends on that registry update.

## Integration handoff and limitations

- The integration agent should regenerate `file_registry.json`, update the root
  `SUPREME_MASTER_RESEARCH_LINKS.md`/navigation as appropriate, run the
  unfiltered suite, and link this pack from the central board.
- No shared `data/`, `reports/`, `docs/`, workflow, root README, or canonical
  `savehumanity/` file was changed by this pack.
- This run did not perform a live Kalshi authentication check, WebSocket
  subscription, order reconciliation, or trade. Existing order IDs and demo
  labels are evidence to audit, not freshly verified exchange state.
- Price ticks with `source=unknown` are descriptive only; they are not claimed
  to be verified live market data. Correlations and slopes are not causal.
- Synthetic classification uses structured labels/provenance rather than
  narrative explanations. Disputed labels remain flagged for manual review.
- No credentials are stored or printed. No real-money endpoint or order path is
  present in this package.
