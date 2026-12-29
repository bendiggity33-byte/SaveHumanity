# STRATEGY LEADERBOARD — gate-configuration tournament

_Generated 2026-12-29T03:14:01Z UTC from 243 stored signals (settled demo trades: 0)._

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
- Counterfactual bets: **8** on $46.62 stake; model-implied ROI 28.0% ($13.06); stable=True; halves=[{'n': 4, 'mean_ev': 0.0381}, {'n': 4, 'mean_ev': 0.0832}]

## Leaderboard (top 25 of sweep, STABLE first, then model-implied ROI)

| Config | Bets | Stake | Model ROI | Model PnL | Mean EV/ct | MTM ROI (n) | WF |
|---|---:|---:|---:|---:|---:|---:|:---:|
| k9|prov+risk|ev0.0|disNone|px0.0 | 10 | $28.70 | 123.5% | $35.45 | $0.087 | 20.6% (10) | STABLE |
| k9|prov+risk|ev0.02|disNone|px0.0 | 10 | $28.70 | 123.5% | $35.45 | $0.087 | 20.6% (10) | STABLE |
| k9|prov+risk|ev0.03|disNone|px0.0 | 10 | $28.70 | 123.5% | $35.45 | $0.087 | 20.6% (10) | STABLE |
| k9|none-research|ev0.0|disNone|px0.0 | 10 | $28.70 | 123.5% | $35.45 | $0.087 | 20.6% (10) | STABLE |
| k9|none-research|ev0.02|disNone|px0.0 | 10 | $28.70 | 123.5% | $35.45 | $0.087 | 20.6% (10) | STABLE |
| k9|none-research|ev0.03|disNone|px0.0 | 10 | $28.70 | 123.5% | $35.45 | $0.087 | 20.6% (10) | STABLE |
| k5|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | 17.8% (12) | STABLE |
| k6|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | 17.8% (12) | STABLE |
| k7|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | 17.8% (12) | STABLE |
| k8|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | 17.8% (12) | STABLE |
| k5|prov+risk|ev0.0|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k5|prov+risk|ev0.02|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k5|prov+risk|ev0.03|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k6|prov+risk|ev0.0|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k6|prov+risk|ev0.02|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k6|prov+risk|ev0.03|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k7|prov+risk|ev0.0|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k7|prov+risk|ev0.02|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k7|prov+risk|ev0.03|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k8|prov+risk|ev0.0|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k8|prov+risk|ev0.02|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k8|prov+risk|ev0.03|disNone|px0.0 | 19 | $72.41 | 69.1% | $50.06 | $0.085 | 7.6% (19) | STABLE |
| k8|none-research|ev0.05|disNone|px0.0 | 43 | $113.50 | 59.1% | $67.04 | $0.126 | 11.4% (43) | STABLE |
| k7|none-research|ev0.05|disNone|px0.0 | 58 | $145.78 | 52.3% | $76.19 | $0.129 | 7.3% (58) | STABLE |
| k5|none-research|ev0.05|disNone|px0.0 | 62 | $155.18 | 49.8% | $77.20 | $0.124 | 6.9% (62) | STABLE |

## Gate funnel (stored pass rates)

| Gate | n | passed | pass % |
|---|---:|---:|---:|
| agreement | 243 | 178 | 73.3% |
| concentration | 243 | 243 | 100.0% |
| edge_ev | 243 | 70 | 28.8% |
| edge_vs_market | 131 | 98 | 74.8% |
| event_integrity | 131 | 131 | 100.0% |
| freshness | 243 | 212 | 87.2% |
| injury_risk | 112 | 112 | 100.0% |
| liquidity | 243 | 107 | 44.0% |
| luck_band | 112 | 112 | 100.0% |
| provenance | 243 | 131 | 53.9% |
| risk_limits | 243 | 52 | 21.4% |
| sample_mc | 243 | 193 | 79.4% |

## Drop-one-gate ablation at emitting thresholds (RESEARCH ONLY)

Hard gates (provenance, risk_limits) are never ablated. A gate whose
removal unlocks many bets is a candidate for better DATA, not for a
looser threshold — see gate_counterfactual repairs in validation.py.

| Ablated gate | Bets unlocked | Model ROI | Stable |
|---|---:|---:|:---:|
| drop `luck_band` | 8 | 28.0% | STABLE |
| drop `sample_mc` | 8 | 28.0% | STABLE |
| drop `injury_risk` | 8 | 28.0% | STABLE |
| drop `liquidity` | 8 | 28.0% | STABLE |
| drop `freshness` | 3 | 9.5% | — |
| drop `edge_ev` | 3 | 9.5% | — |
| drop `agreement` | 3 | 9.5% | — |
| drop `concentration` | 3 | 9.5% | — |
| drop `edge_vs_market` | 3 | 9.5% | — |
| drop `event_integrity` | 3 | 9.5% | — |

## Realized demo ledger by strategy (ground truth)

| Strategy | Settled | Closed | Resting/Exec | Realized cost $ | Realized PnL $ | Realized ROI |
|---|---:|---:|---:|---:|---:|---:|
| SH-9531E0EA-integrated-cycle-v1 | 0 | 0 | 2 | 0.00 | 0.00 | n/a (settled_n=0) |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0 | 0 | 7 | 0.00 | 0.00 | n/a (settled_n=0) |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0 | 2 | 8 | 4.84 | -0.59 | -12.2% |

_Counterfactual replay of stored signals under candidate gate configurations with real 1-unit staking. Ranking ROI is MODEL-IMPLIED expected ROI (frozen model probs), not realized; settled_n is reported separately and is the only ground truth._
