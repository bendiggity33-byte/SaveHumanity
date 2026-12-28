# STRATEGY LAB V2 — GATE-COUNT ABLATION RESEARCH

_Run `0d7db9a19e44b34d` · analysis schema `2.1` · frozen strategy specs `2.0.0` · generated 2026-12-28T21:12:24.531780Z_

> **PAPER RESEARCH ONLY — NO ORDERS PLACED.** This is a read-only replay of archived Kalshi DEMO quotes and verified finalized resolutions. It is not a live/demo trade execution, not realized exchange ROI, and not a recommendation to trade. No Ed25519 authentication check or exchange order was performed for this run.

## Scope and provenance

- Same inputs as the point-in-time calibration: **58 verified resolved markets**, split chronologically into **40 development** and **18 holdout** markets.
- Archive: `data/sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz`
  SHA-256 `7e86b98498dae546e1f9ec0b15567bf39d73f63e5fd59eb15d3df904793b5fce`
- Resolutions: `data/strategy_lab/verified_resolutions.jsonl`
  SHA-256 `f43b58a343e07deb94fe3de6a48e289324d571356f27afaf79e1ed9fbc02cf99`
- Grid: **35 frozen specifications** = 5 models × gate counts **G4–G10**. The gate sets are nested; signals, thresholds, sizing, and settlement rules remain those in the frozen specs.
- Final compact run: `data/strategy_lab_v2/strategy_lab_v2_run__sh-406dbd6da4fcf9da.json`
  Checkpoint: `data/strategy_lab_v2/checkpoint.json`
  Leaderboard: [STRATEGY_LAB_V2_LEADERBOARD.md](STRATEGY_LAB_V2_LEADERBOARD.md)
- Earlier diagnostic-only v2 run `7d7aed5bc499836a` (`data/strategy_lab_v2/strategy_lab_v2_run__sh-d347fc523d137f86.json`) and its report snapshot are retained; the final run adds explicit sensitivity and pass-rule diagnostics.

## Pass-rule audit — important limitation

All four hard gates are separately mandatory. The frozen 75% fraction therefore gives these **effective** pass rules:

| Gate count | Required selected gates passed | Maximum failed gates |
|---|---:|---:|
| G4 | 4/4 | 0 |
| G5 | 4/5 | 1 |
| G6 | 5/6 | 1 |
| G7 | 6/7 | 1 |
| G8 | 6/8 | 2 |
| G9 | 7/9 | 2 |
| G10 | 8/10 | 2 |

Thus the gate **sets** are nested, but eligibility is not strictly nested across the full ladder: G8–G10 can permit more failed soft gates than G5–G7. This run must not be described as a monotonic safety ablation. No specification was changed after seeing these outcomes; a future pass-rule change requires a new frozen version.

## Holdout results

Every gate count within a model has the same holdout metric signature in this sample. Rows overlap across competing strategies and must not be summed into portfolio PnL.

| Model | Settled | Paper PnL $ | ROI on settled cost | Win rate | Max drawdown |
|---|---:|---:|---:|---:|---:|
| market | 0 | 0.000000 | n/a | n/a | 0.0000% |
| momentum_short | 12 | -3.596275 | -11.8964% | 83.3333% | 0.9204% |
| momentum_blend | 12 | -3.173050 | -9.6798% | 83.3333% | 0.9204% |
| reversion_short | 12 | 16.523640 | 51.9611% | 8.3333% | 2.4685% |
| reversion_blend | 12 | 13.825485 | 40.2489% | 8.3333% | 2.7274% |

PnL is contract-weighted, while win rate is position-count-based. A high PnL with a low win rate, or negative PnL with a high win rate, can therefore occur when contract counts and entry prices differ; neither figure alone establishes expected value.

## Development and full-period gate-count differences

| Scope | Model | Gate-count group | Settled | Paper PnL $ | ROI |
|---|---|---|---:|---:|---:|
| development | momentum_short | G4–G9 | 7 | 6.595789 | 31.8483% |
| development | momentum_short | G10 | 6 | 5.652220 | 30.2258% |
| development | reversion_short | G4–G9 | 7 | -7.417635 | -35.8860% |
| development | reversion_short | G10 | 6 | -4.927679 | -26.9419% |
| full | momentum_short | G4–G9 | 19 | 2.999514 | 5.8883% |
| full | momentum_short | G10 | 18 | 2.055945 | 4.2018% |
| full | reversion_short | G4–G9 | 19 | 9.106005 | 17.3547% |
| full | reversion_short | G10 | 18 | 11.595961 | 23.1503% |

`momentum_blend` and `reversion_blend` had one metric signature across G4–G10 in each scope. `market` had zero paper entries in every scope. The complete 15-row model/scope sensitivity table, including win rate and paper-entry counts, is in the [leaderboard](STRATEGY_LAB_V2_LEADERBOARD.md) and final run JSON.

## Interpretation and suggestions

1. **No measurable holdout gate-count effect was observed.** This is not evidence that extra gates are unnecessary or safe: only 18 holdout markets and 12 settled rows per non-market model are available, and shared hard vetoes/risk limits can dominate the sample.
2. **Development and full-period results are gate-count-sensitive for `momentum_short` and `reversion_short`.** These differences are descriptive, not evidence for tuning G10 or selecting a winner.
3. **Do not rank deployment from these paper rows.** The results are provisional and overlapping; no statistical significance or realizable ROI is claimed.
4. **Preserve all losing and zero-settlement configurations.** Use their gate-failure counts to pre-register a new version with an explicit, monotonic pass rule and independent data, rather than editing this frozen experiment.
5. Before any separately authorized Kalshi DEMO execution, complete the standing Ed25519 authentication and audit checks and reconcile actual NO ask/fill/fee fields. This report does not claim those checks or executions occurred.

## FLAGGED FOR REVIEW

- Archived DEMO quotes are counterfactual inputs; actual fills, slippage, fees, geo eligibility, and settlement were not observed.
- NO-side entries use the labelled implied-NO complement assumption (`1 - YES bid`); fees use the frozen approximate fee model.
- The chronological holdout is small and not a random sample. Strategy rows overlap and are not independent portfolio observations.
- The fixed 75% rule is not strictly nested in eligibility, as detailed above.
- Large position and near-miss ledgers are retained locally but ignored by Git; the compact run JSON contains aggregate gate-failure counts and the frozen specs plus immutable inputs support regeneration.

## Reproduction

```bash
python -m savehumanity.strategy_lab \
  --spec-set v2 \
  --resolutions data/strategy_lab/verified_resolutions.jsonl
```

The exact input hashes, specification hashes, split, aggregate metrics, gate-failure counts, bootstrap diagnostics, and output paths are recorded in the [final run JSON](../data/strategy_lab_v2/strategy_lab_v2_run__sh-406dbd6da4fcf9da.json).
