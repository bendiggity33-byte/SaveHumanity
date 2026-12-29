# STRATEGY LEADERBOARD — gate-configuration tournament

_Generated 2026-12-29T03:25:19Z UTC from 297 stored signals (settled demo trades: 0)._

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
- Counterfactual bets: **10** on $56.32 stake; model-implied ROI 25.9% ($14.61); stable=True; halves=[{'n': 5, 'mean_ev': 0.0649}, {'n': 5, 'mean_ev': 0.0447}]

## Leaderboard (top 25 of sweep, STABLE first, then model-implied ROI)

| Config | Bets | Stake | Model ROI | Model PnL | Mean EV/ct | MTM ROI (n) | WF |
|---|---:|---:|---:|---:|---:|---:|:---:|
| k5|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | 12.6% (12) | STABLE |
| k6|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | 12.6% (12) | STABLE |
| k7|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | 12.6% (12) | STABLE |
| k8|prov+risk|ev0.05|disNone|px0.0 | 12 | $43.36 | 107.6% | $46.66 | $0.111 | 12.6% (12) | STABLE |
| k9|prov+risk|ev0.0|disNone|px0.0 | 12 | $38.40 | 96.3% | $36.99 | $0.078 | 9.2% (12) | STABLE |
| k9|prov+risk|ev0.02|disNone|px0.0 | 12 | $38.40 | 96.3% | $36.99 | $0.078 | 9.2% (12) | STABLE |
| k9|prov+risk|ev0.03|disNone|px0.0 | 12 | $38.40 | 96.3% | $36.99 | $0.078 | 9.2% (12) | STABLE |
| k9|none-research|ev0.0|disNone|px0.0 | 12 | $38.40 | 96.3% | $36.99 | $0.078 | 9.2% (12) | STABLE |
| k9|none-research|ev0.02|disNone|px0.0 | 12 | $38.40 | 96.3% | $36.99 | $0.078 | 9.2% (12) | STABLE |
| k9|none-research|ev0.03|disNone|px0.0 | 12 | $38.40 | 96.3% | $36.99 | $0.078 | 9.2% (12) | STABLE |
| k5|prov+risk|ev0.0|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k5|prov+risk|ev0.02|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k5|prov+risk|ev0.03|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k6|prov+risk|ev0.0|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k6|prov+risk|ev0.02|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k6|prov+risk|ev0.03|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k7|prov+risk|ev0.0|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k7|prov+risk|ev0.02|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k7|prov+risk|ev0.03|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k8|prov+risk|ev0.0|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k8|prov+risk|ev0.02|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k8|prov+risk|ev0.03|disNone|px0.0 | 21 | $82.11 | 62.9% | $51.61 | $0.080 | 3.8% (21) | STABLE |
| k8|none-research|ev0.05|disNone|px0.0 | 47 | $137.48 | 55.7% | $76.61 | $0.127 | 2.9% (47) | STABLE |
| k7|none-research|ev0.05|disNone|px0.0 | 64 | $174.09 | 49.5% | $86.21 | $0.128 | 1.0% (64) | STABLE |
| k5|none-research|ev0.05|disNone|px0.0 | 68 | $183.49 | 47.5% | $87.23 | $0.123 | 0.9% (68) | STABLE |

## Gate funnel (stored pass rates)

| Gate | n | passed | pass % |
|---|---:|---:|---:|
| agreement | 297 | 229 | 77.1% |
| concentration | 297 | 297 | 100.0% |
| edge_ev | 297 | 80 | 26.9% |
| edge_vs_market | 177 | 130 | 73.4% |
| event_integrity | 177 | 177 | 100.0% |
| freshness | 297 | 258 | 86.9% |
| injury_risk | 120 | 120 | 100.0% |
| liquidity | 297 | 127 | 42.8% |
| luck_band | 120 | 120 | 100.0% |
| provenance | 297 | 177 | 59.6% |
| risk_limits | 297 | 58 | 19.5% |
| sample_mc | 297 | 247 | 83.2% |

## Drop-one-gate ablation at emitting thresholds (RESEARCH ONLY)

Hard gates (provenance, risk_limits) are never ablated. A gate whose
removal unlocks many bets is a candidate for better DATA, not for a
looser threshold — see gate_counterfactual repairs in validation.py.

| Ablated gate | Bets unlocked | Model ROI | Stable |
|---|---:|---:|:---:|
| drop `luck_band` | 10 | 25.9% | STABLE |
| drop `sample_mc` | 10 | 25.9% | STABLE |
| drop `injury_risk` | 10 | 25.9% | STABLE |
| drop `liquidity` | 10 | 25.9% | STABLE |
| drop `freshness` | 5 | 12.4% | STABLE |
| drop `edge_ev` | 5 | 12.4% | STABLE |
| drop `agreement` | 5 | 12.4% | STABLE |
| drop `concentration` | 5 | 12.4% | STABLE |
| drop `edge_vs_market` | 5 | 12.4% | STABLE |
| drop `event_integrity` | 5 | 12.4% | STABLE |

## Realized demo ledger by strategy (ground truth)

| Strategy | Settled | Closed | Resting/Exec | Realized cost $ | Realized PnL $ | Realized ROI |
|---|---:|---:|---:|---:|---:|---:|
| SH-9531E0EA-integrated-cycle-v1 | 0 | 0 | 2 | 0.00 | 0.00 | n/a (settled_n=0) |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0 | 0 | 7 | 0.00 | 0.00 | n/a (settled_n=0) |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0 | 2 | 8 | 4.84 | -0.59 | -12.2% |

_Counterfactual replay of stored signals under candidate gate configurations with real 1-unit staking. Ranking ROI is MODEL-IMPLIED expected ROI (frozen model probs), not realized; settled_n is reported separately and is the only ground truth._
