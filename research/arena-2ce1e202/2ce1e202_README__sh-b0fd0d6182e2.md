# Issue #64 branch-local audit

Scope: `research/arena-2ce1e202/**` only. This is a read-only audit of stored SQLite, JSON, JSONL, CSV, and Markdown artifacts. It does not fetch live markets, authenticate to Kalshi, place demo or real-money orders, or write shared reports, dashboards, databases, registries, workflows, or master links.

## Reproduce

From the repository root:

```bash
.venv/bin/python research/arena-2ce1e202/2ce1e202_audit__sh-b0fd0d6182e2.py \
  --output-dir research/arena-2ce1e202/audit_output
.venv/bin/python -m pytest research/arena-2ce1e202/tests/test_audit.py -q
```

The audit uses only the Python standard library. Tests use `pytest` and temporary directories; the scratch end-to-end test verifies that its input SQLite file is byte-for-byte unchanged.

## Outputs

- `audit_output/2ce1e202_report__sh-c61783bc80a1.md` — detailed coverage, price/time, gate, sizing, ranking, correlation, finding, limitation, and open-question report.
- `audit_output/2ce1e202_results__sh-00ac8dfae1c2.json` — machine-readable summary and safe findings.
- `audit_output/2ce1e202_markets__sh-677a2259b54e.csv` — normalized stored-demo market rows with USD prices and seconds-to-close.
- `audit_output/2ce1e202_trade_audit__sh-38dc2b4d9007.csv` — trade-like record classes, sizing, gate integrity, and exclusion reasons.
- `audit_output/2ce1e202_findings__sh-a3427adb7d22.csv` — deduplicated review findings with locations and recommendations.

## Interpretation rules

- A stored `kalshi_demo` row is a snapshot, not a newly verified live quote or fill.
- Synthetic, paper, replay, mock, and unverified records are excluded from verified-demo performance rankings and correlations.
- Wide, locked, missing, invalid, and crossed books are not used for slope fitting. Jump diagnostics retain quote-quality labels and do not infer news causation.
- Ledger `verified_with_exclusions` means the listed envelope fields are outside the hash body; `unverified` means this audit does not support the format.
- Legacy unit-dollar definitions are reported, not silently harmonized. Records above the v2 one-unit cap are flagged for review.
