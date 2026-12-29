# ROI leaderboard — Kalshi research (DEMO only)

> **READ-ONLY / NO ORDERS.** This is an offline recomputation from frozen result JSON. Archived-DEMO quotes, official/paper settlements, synthetic fixtures, and verified DEMO fills are separate evidence scopes.

Research reference date: `2026-12-28`. A rank requires **at least five eligible settled trades**; smaller samples are descriptive only. ROI is `settled PnL / positive settled stake`, not a probability or a verified-trading claim.

## Archived-DEMO paper ROI

| Rank | Strategy | Evidence | Evaluations | Paper trades | Settled | Cost $ | PnL $ | ROI % | Win rate | Avg gates | Verified demo | Rank reason |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| — | `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | 34 | 0 | 0 | 0.0000 | 0.0000 | — | — | 68.53% | 0 | no eligible settled records |
| — | `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | 34 | 0 | 0 | 0.0000 | 0.0000 | — | — | 64.41% | 0 | no eligible settled records |
| — | `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | 34 | 0 | 0 | 0.0000 | 0.0000 | — | — | 67.65% | 0 | no eligible settled records |

## Official / generic paper ROI

_No official/generic paper result artifacts._

## Synthetic-paper mechanism tests — not trading evidence

| Rank | Strategy | Evidence | Evaluations | Paper trades | Settled | Cost $ | PnL $ | ROI % | Win rate | Avg gates | Verified demo | Rank reason |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | 60 | 44 | 44 | 183.3566 | -3.3566 | -1.8307 | 59.09% | 88.33% | 0 | — |

## Verified DEMO fills

_Verified DEMO fills in the canonical frozen ROI inputs: 0. No verified-demo ROI ranking is available._

## Scope of the verified-DEMO count

The count covers only the canonical frozen result JSON files listed in the ROI manifest. Legacy trade reports/database rows are not silently promoted to verified settlements; early exits and open/resting records require explicit verified fill and settlement evidence before ROI ranking.

## FLAGGED FOR REVIEW

- `research/arena-4262360a/generated/walkforward_results__sh-21f279a13761fff6.json`: data_through_after_research_reference_date, generated_at_after_research_reference_date; retain as a labelled historical mechanism test, not current verified evidence.
- Gate ablation: **INSUFFICIENT_SAMPLE**. Only 0 actual settled picks with verified outcomes; 100 required before ablation conclusions or threshold proposals. No new ablation run was performed.
- Frozen artifacts do not supply exit prices, explicit exit times, or category/market-type labels; those fields remain `not_supplied`/null rather than being inferred.
- The pre-existing `research/arena-demo-replay/leaderboard.md` is retained unchanged as historical evidence. Its zero-trade rank defect is corrected in future replay output and in this new ROI report.

## Reproduce and audit

```bash
python3 -m sh_4262360a.roi_analysis \
  --output-dir research/arena-demo-replay/roi
```

Detailed metrics, trade-level fields, all input fingerprints, and the complete artifact inventory: [research/arena-demo-replay/roi/leaderboard.md](research/arena-demo-replay/roi/leaderboard.md). Signal/category tables: [ROI_BY_SIGNAL.md](ROI_BY_SIGNAL.md).
