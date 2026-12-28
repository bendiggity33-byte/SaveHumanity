# STRATEGY LEADERBOARD — gate-configuration tournament

_Generated 2026-12-28T07:05:26Z UTC from 193 stored signals (settled demo trades: 0)._

> **How to read ROI here:** with settled_n=0, counterfactual ROI is 
> **model-implied expected ROI** at frozen model probabilities (plus a
> mark-to-market column at latest usable prices). It ranks hypotheses;
> it is not realized profit. Realized ROI only exists in the ledger
> section below. STABLE = positive mean model-EV in BOTH walk-forward
> time halves (anti-overfit guard); unstable configs never lead.
> ELIGIBLE additionally requires >=10 counterfactual bets — a triple-digit
> ROI on a handful of signals is sampling noise, not an edge, and the
> pre-guard v1 signals (incl. decided-market incidents) are replayed
> here under today's guards, which correctly block most of them.

## Current emitting configuration

- Config: `k>=8/10 hard[provenance+risk_limits] EV>=0.03 dis<=0.15 px>=0.1`
- Counterfactual bets: **1** on $2.46 stake; model-implied ROI 8.6% ($0.21); stable=False; halves=[]

## Leaderboard (top 25 of sweep, STABLE first, then model-implied ROI)

| Config | Bets | Stake | Model ROI | Model PnL | Mean EV/ct | MTM ROI (n) | WF |
|---|---:|---:|---:|---:|---:|---:|:---:|
| k5|prov+risk|ev0.05|disNone|px0.0 | 10 | $23.36 | 156.6% | $36.58 | $0.108 | 24.0% (10) | STABLE |
| k6|prov+risk|ev0.05|disNone|px0.0 | 10 | $23.36 | 156.6% | $36.58 | $0.108 | 24.0% (10) | STABLE |
| k7|prov+risk|ev0.05|disNone|px0.0 | 10 | $23.36 | 156.6% | $36.58 | $0.108 | 24.0% (10) | STABLE |
| k8|prov+risk|ev0.05|disNone|px0.0 | 10 | $23.36 | 156.6% | $36.58 | $0.108 | 24.0% (10) | STABLE |
| k5|prov+risk|ev0.0|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k5|prov+risk|ev0.02|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k5|prov+risk|ev0.03|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k6|prov+risk|ev0.0|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k6|prov+risk|ev0.02|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k6|prov+risk|ev0.03|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k7|prov+risk|ev0.0|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k7|prov+risk|ev0.02|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k7|prov+risk|ev0.03|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k8|prov+risk|ev0.0|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k8|prov+risk|ev0.02|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k8|prov+risk|ev0.03|disNone|px0.0 | 12 | $28.25 | 131.7% | $37.21 | $0.097 | 11.3% (12) | STABLE |
| k8|none-research|ev0.05|disNone|px0.0 | 40 | $88.70 | 62.1% | $55.12 | $0.127 | 11.0% (40) | STABLE |
| k8|none-research|ev0.0|disNone|px0.0 | 42 | $93.59 | 59.6% | $55.75 | $0.122 | 7.9% (42) | STABLE |
| k8|none-research|ev0.02|disNone|px0.0 | 42 | $93.59 | 59.6% | $55.75 | $0.122 | 7.9% (42) | STABLE |
| k8|none-research|ev0.03|disNone|px0.0 | 42 | $93.59 | 59.6% | $55.75 | $0.122 | 7.9% (42) | STABLE |
| k7|none-research|ev0.05|disNone|px0.0 | 53 | $116.90 | 53.8% | $62.84 | $0.128 | 6.4% (53) | STABLE |
| k7|none-research|ev0.03|disNone|px0.0 | 56 | $123.94 | 51.4% | $63.68 | $0.123 | 4.0% (56) | STABLE |
| k5|none-research|ev0.05|disNone|px0.0 | 56 | $123.95 | 51.3% | $63.60 | $0.124 | 6.0% (56) | STABLE |
| k6|none-research|ev0.05|disNone|px0.0 | 56 | $123.95 | 51.3% | $63.60 | $0.124 | 6.0% (56) | STABLE |
| k7|none-research|ev0.02|disNone|px0.0 | 58 | $128.52 | 49.8% | $64.04 | $0.120 | 3.5% (58) | STABLE |

## Gate funnel (stored pass rates)

| Gate | n | passed | pass % |
|---|---:|---:|---:|
| agreement | 193 | 130 | 67.4% |
| concentration | 193 | 193 | 100.0% |
| edge_ev | 193 | 59 | 30.6% |
| edge_vs_market | 89 | 67 | 75.3% |
| event_integrity | 89 | 89 | 100.0% |
| freshness | 193 | 170 | 88.1% |
| injury_risk | 104 | 104 | 100.0% |
| liquidity | 193 | 91 | 47.2% |
| luck_band | 104 | 104 | 100.0% |
| provenance | 193 | 89 | 46.1% |
| risk_limits | 193 | 42 | 21.8% |
| sample_mc | 193 | 193 | 100.0% |

## Drop-one-gate ablation at emitting thresholds (RESEARCH ONLY)

Hard gates (provenance, risk_limits) are never ablated. A gate whose
removal unlocks many bets is a candidate for better DATA, not for a
looser threshold — see gate_counterfactual repairs in validation.py.

| Ablated gate | Bets unlocked | Model ROI | Stable |
|---|---:|---:|:---:|
| drop `freshness` | 1 | 8.6% | — |
| drop `edge_ev` | 1 | 8.6% | — |
| drop `agreement` | 1 | 8.6% | — |
| drop `luck_band` | 1 | 8.6% | — |
| drop `sample_mc` | 1 | 8.6% | — |
| drop `injury_risk` | 1 | 8.6% | — |
| drop `liquidity` | 1 | 8.6% | — |
| drop `concentration` | 1 | 8.6% | — |
| drop `edge_vs_market` | 1 | 8.6% | — |
| drop `event_integrity` | 1 | 8.6% | — |

## Realized demo ledger by strategy (ground truth)

| Strategy | Settled | Closed | Resting/Exec | Realized cost $ | Realized PnL $ | Realized ROI |
|---|---:|---:|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0 | 2 | 8 | 4.84 | -0.59 | -12.2% |

_Counterfactual replay of stored signals under candidate gate configurations with real 1-unit staking. Ranking ROI is MODEL-IMPLIED expected ROI (frozen model probs), not realized; settled_n is reported separately and is the only ground truth._
