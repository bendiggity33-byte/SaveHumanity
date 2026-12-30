# STRATEGY LEADERBOARD — gate-configuration tournament

_Generated 2026-12-30T16:43:28Z UTC from 351 stored signals (settled demo trades: 0)._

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
- Counterfactual bets: **12** on $66.11 stake; model-implied ROI 25.2% ($16.66); stable=True; halves=[{'n': 6, 'mean_ev': 0.06}, {'n': 6, 'mean_ev': 0.0437}]

## Leaderboard (top 25 of sweep, STABLE first, then model-implied ROI)

| Config | Bets | Stake | Model ROI | Model PnL | Mean EV/ct | MTM ROI (n) | WF |
|---|---:|---:|---:|---:|---:|---:|:---:|
| k1|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | -23.5% (12) | STABLE |
| k2|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | -23.5% (12) | STABLE |
| k3|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | -23.5% (12) | STABLE |
| k4|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | -23.5% (12) | STABLE |
| k5|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | -23.5% (12) | STABLE |
| k6|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | -23.5% (12) | STABLE |
| k7|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | -23.5% (12) | STABLE |
| k8|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | -23.5% (12) | STABLE |
| k9|prov+risk|ev0.0|disNone|px0.0 | 14 | $48.19 | 81.0% | $39.04 | $0.072 | -4.9% (14) | STABLE |
| k9|prov+risk|ev0.02|disNone|px0.0 | 14 | $48.19 | 81.0% | $39.04 | $0.072 | -4.9% (14) | STABLE |
| k9|prov+risk|ev0.03|disNone|px0.0 | 14 | $48.19 | 81.0% | $39.04 | $0.072 | -4.9% (14) | STABLE |
| k9|none-research|ev0.0|disNone|px0.0 | 14 | $48.19 | 81.0% | $39.04 | $0.072 | -4.9% (14) | STABLE |
| k9|none-research|ev0.02|disNone|px0.0 | 14 | $48.19 | 81.0% | $39.04 | $0.072 | -4.9% (14) | STABLE |
| k9|none-research|ev0.03|disNone|px0.0 | 14 | $48.19 | 81.0% | $39.04 | $0.072 | -4.9% (14) | STABLE |
| k1|prov+risk|ev0.0|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k1|prov+risk|ev0.02|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k1|prov+risk|ev0.03|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k2|prov+risk|ev0.0|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k2|prov+risk|ev0.02|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k2|prov+risk|ev0.03|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k3|prov+risk|ev0.0|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k3|prov+risk|ev0.02|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k3|prov+risk|ev0.03|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k4|prov+risk|ev0.0|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |
| k4|prov+risk|ev0.02|disNone|px0.0 | 23 | $91.90 | 58.4% | $53.66 | $0.076 | -27.3% (23) | STABLE |

## Gate funnel (stored pass rates)

| Gate | n | passed | pass % |
|---|---:|---:|---:|
| agreement | 351 | 276 | 78.6% |
| concentration | 351 | 351 | 100.0% |
| edge_ev | 351 | 90 | 25.6% |
| edge_vs_market | 223 | 163 | 73.1% |
| event_integrity | 223 | 223 | 100.0% |
| freshness | 351 | 304 | 86.6% |
| injury_risk | 128 | 128 | 100.0% |
| liquidity | 351 | 147 | 41.9% |
| luck_band | 128 | 128 | 100.0% |
| provenance | 351 | 223 | 63.5% |
| risk_limits | 351 | 64 | 18.2% |
| sample_mc | 351 | 301 | 85.8% |

## Drop-one-gate ablation at emitting thresholds (RESEARCH ONLY)

Hard gates (provenance, risk_limits) are never ablated. A gate whose
removal unlocks many bets is a candidate for better DATA, not for a
looser threshold — see gate_counterfactual repairs in validation.py.

| Ablated gate | Bets unlocked | Model ROI | Stable |
|---|---:|---:|:---:|
| drop `luck_band` | 12 | 25.2% | STABLE |
| drop `sample_mc` | 12 | 25.2% | STABLE |
| drop `injury_risk` | 12 | 25.2% | STABLE |
| drop `liquidity` | 12 | 25.2% | STABLE |
| drop `freshness` | 7 | 15.0% | STABLE |
| drop `edge_ev` | 7 | 15.0% | STABLE |
| drop `agreement` | 7 | 15.0% | STABLE |
| drop `concentration` | 7 | 15.0% | STABLE |
| drop `edge_vs_market` | 7 | 15.0% | STABLE |
| drop `event_integrity` | 7 | 15.0% | STABLE |

## Realized demo ledger by strategy (ground truth)

| Strategy | Settled | Closed | Resting/Exec | Realized cost $ | Realized PnL $ | Realized ROI |
|---|---:|---:|---:|---:|---:|---:|
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0 | 1 | 8 | 5.12 | 8.74 | 170.7% |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0 | 2 | 8 | 5.11 | -0.86 | -16.8% |
| SH-9531E0EA-integrated-cycle-v1 | 0 | 2 | 11 | 5.20 | -2.65 | -51.0% |

_Counterfactual replay of stored signals under candidate gate configurations with real 1-unit staking. Ranking ROI is MODEL-IMPLIED expected ROI (frozen model probs), not realized; settled_n is reported separately and is the only ground truth._
