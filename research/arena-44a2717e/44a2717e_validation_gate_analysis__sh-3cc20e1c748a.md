# Validation-gate analysis — session 44a2717e

_Generated 2026-12-25 22:52:19Z. Source: scratch seed-mode run, labeled SYNTHETIC_SEED._

> Provenance hard gate fails by design (synthetic data). No signal is bettable in seed mode. This report exists to make the 10-gate semantics and the 75% threshold auditable.

## Threshold semantics (code: `validation.py` + `config.py`)
- Bet rule: `pass_fraction >= min_gate_fraction (0.75) AND hard gates (PROVENANCE, RISK_LIMITS) pass`.
- With 10 integer gates, 0.75 passes == 7.5/10, so the effective rule is **8/10** (shown per-signal).
- Hard gates must pass even when the fraction is met: any seed signal fails PROVENANCE, so the effective decision in this run is REJECT for everything.

## Threshold sensitivity across signals
| Gate threshold | Signals passing gates | Signals ALSO passing hard gates | Decision would be |
|---|---|---|---|
| >= 60% | 8/8 | 0/8 | REJECT (hard/provenance gate fails) |
| >= 70% | 5/8 | 0/8 | REJECT (hard/provenance gate fails) |
| >= 75% | 3/8 | 0/8 | REJECT (hard/provenance gate fails) |
| >= 80% | 3/8 | 0/8 | REJECT (hard/provenance gate fails) |
| >= 90% | 0/8 | 0/8 | REJECT (hard/provenance gate fails) |

- Signals at >=75%: 3/8 (would pass the gate-fraction rule, but all fail PROVENANCE).
- Signals at >=80%: 3/8.
- Signals passing hard gates: 0/8 (none in seed mode, by design).

## Per-signal gate table (10 gates each)
| Signal | Ticker | Gates passed | Failed gates | Fraction | Decision |
|---|---|---|---|---|---|
| 1 | KXNRA-SEED-AUREMP-AUR | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | 70% | REJECT |
| 2 | KXNRA-SEEDP001-PROP | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | 60% | REJECT |
| 3 | KXNRA-SEEDP002-PROP | 8/10 | LIQUIDITY, PROVENANCE | 80% | REJECT |
| 4 | KXNRA-SEEDP025-PROP | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | 60% | REJECT |
| 5 | KXNRA-SEEDP026-PROP | 8/10 | LIQUIDITY, PROVENANCE | 80% | REJECT |
| 6 | KXNFL-SEED-MTNSUM-MTN | 6/10 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS | 60% | REJECT |
| 7 | KXNRA-SEED-HARLAK-HAR | 8/10 | AGREEMENT, PROVENANCE | 80% | REJECT |
| 8 | KXNCAAM-SEED-GLKPA | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | 70% | REJECT |

## Gate block frequencies (signals blocked by gate)
| Gate | Blocked |
|---|---|
| PROVENANCE | 8/8 |
| EDGE_EV | 5/8 |
| RISK_LIMITS | 5/8 |
| LIQUIDITY | 4/8 |
| AGREEMENT | 2/8 |

## Per-gate detail (value, passed)
### Signal 1 — KXNRA-SEED-AUREMP-AUR (NBA moneyline, Empire Statesmen @ Aurora Aces, 2026-12-26)
| Gate | Value | Passed |
|---|---|---|
| AGREEMENT | 0.1082 | PASS |
| CONCENTRATION | 0.0 | PASS |
| EDGE_EV | -0.0236 | FAIL |
| FRESHNESS | {'schedule': 2.6177697711520724e-06, 'stats': 2.619955274793837e-06, 'injuries': 2.621346049838596e-06, 'market': 2.8336710400051543e-06} | PASS |
| INJURY_RISK | 0.0812 | PASS |
| LIQUIDITY | spread=0.039999999999999925 OI=500 | PASS |
| LUCK_BAND | 1.674 | PASS |
| PROVENANCE | False | FAIL |
| RISK_LIMITS | units=0 used_today=0 dup=False | FAIL |
| SAMPLE_MC | n=20000 stderr=0.0035 | PASS |

### Signal 2 — KXNRA-SEEDP001-PROP (NBA player_prop, Empire Statesmen @ Aurora Aces, 2026-12-26)
| Gate | Value | Passed |
|---|---|---|
| AGREEMENT | 0.1082 | PASS |
| CONCENTRATION | 0.0 | PASS |
| EDGE_EV | -0.3306 | FAIL |
| FRESHNESS | {'schedule': 2.6177697711520724e-06, 'stats': 2.619955274793837e-06, 'injuries': 2.621346049838596e-06, 'market': 2.8336710400051543e-06} | PASS |
| INJURY_RISK | 0.0812 | PASS |
| LIQUIDITY | spread=0.06000000000000005 OI=120 | FAIL |
| LUCK_BAND | 1.674 | PASS |
| PROVENANCE | False | FAIL |
| RISK_LIMITS | units=0 used_today=0 dup=False | FAIL |
| SAMPLE_MC | n=20000 stderr=0.0035 | PASS |

### Signal 3 — KXNRA-SEEDP002-PROP (NBA player_prop, Empire Statesmen @ Aurora Aces, 2026-12-26)
| Gate | Value | Passed |
|---|---|---|
| AGREEMENT | 0.1082 | PASS |
| CONCENTRATION | 0.0204 | PASS |
| EDGE_EV | 0.1036 | PASS |
| FRESHNESS | {'schedule': 2.6177697711520724e-06, 'stats': 2.619955274793837e-06, 'injuries': 2.621346049838596e-06, 'market': 2.8336710400051543e-06} | PASS |
| INJURY_RISK | 0.0812 | PASS |
| LIQUIDITY | spread=0.06000000000000005 OI=120 | FAIL |
| LUCK_BAND | 1.674 | PASS |
| PROVENANCE | False | FAIL |
| RISK_LIMITS | units=4 used_today=0 dup=False | PASS |
| SAMPLE_MC | n=20000 stderr=0.0035 | PASS |

### Signal 4 — KXNRA-SEEDP025-PROP (NBA player_prop, Empire Statesmen @ Aurora Aces, 2026-12-26)
| Gate | Value | Passed |
|---|---|---|
| AGREEMENT | 0.1082 | PASS |
| CONCENTRATION | 0.0 | PASS |
| EDGE_EV | -0.5263 | FAIL |
| FRESHNESS | {'schedule': 2.6177697711520724e-06, 'stats': 2.619955274793837e-06, 'injuries': 2.621346049838596e-06, 'market': 2.8336710400051543e-06} | PASS |
| INJURY_RISK | 0.0812 | PASS |
| LIQUIDITY | spread=0.06000000000000005 OI=120 | FAIL |
| LUCK_BAND | 1.674 | PASS |
| PROVENANCE | False | FAIL |
| RISK_LIMITS | units=0 used_today=0 dup=False | FAIL |
| SAMPLE_MC | n=20000 stderr=0.0035 | PASS |

### Signal 5 — KXNRA-SEEDP026-PROP (NBA player_prop, Empire Statesmen @ Aurora Aces, 2026-12-26)
| Gate | Value | Passed |
|---|---|---|
| AGREEMENT | 0.1082 | PASS |
| CONCENTRATION | 0.0255 | PASS |
| EDGE_EV | 0.2473 | PASS |
| FRESHNESS | {'schedule': 2.6177697711520724e-06, 'stats': 2.619955274793837e-06, 'injuries': 2.621346049838596e-06, 'market': 2.8336710400051543e-06} | PASS |
| INJURY_RISK | 0.0812 | PASS |
| LIQUIDITY | spread=0.06000000000000005 OI=120 | FAIL |
| LUCK_BAND | 1.674 | PASS |
| PROVENANCE | False | FAIL |
| RISK_LIMITS | units=5 used_today=0 dup=False | PASS |
| SAMPLE_MC | n=20000 stderr=0.0035 | PASS |

### Signal 6 — KXNFL-SEED-MTNSUM-MTN (NFL moneyline, Summit Peaks @ Mountain Lions, 2026-12-27)
| Gate | Value | Passed |
|---|---|---|
| AGREEMENT | 0.3857 | FAIL |
| CONCENTRATION | 0.0 | PASS |
| EDGE_EV | -0.0747 | FAIL |
| FRESHNESS | {'schedule': 2.6177697711520724e-06, 'stats': 2.619955274793837e-06, 'injuries': 2.621346049838596e-06, 'market': 2.8336710400051543e-06} | PASS |
| INJURY_RISK | 0.0 | PASS |
| LIQUIDITY | spread=0.040000000000000036 OI=500 | PASS |
| LUCK_BAND | 0.599 | PASS |
| PROVENANCE | False | FAIL |
| RISK_LIMITS | units=0 used_today=0 dup=False | FAIL |
| SAMPLE_MC | n=20000 stderr=0.0032 | PASS |

### Signal 7 — KXNRA-SEED-HARLAK-HAR (NBA moneyline, Lakeside Otters @ Harbor City Tides, 2026-12-27)
| Gate | Value | Passed |
|---|---|---|
| AGREEMENT | 0.1633 | FAIL |
| CONCENTRATION | 0.0094 | PASS |
| EDGE_EV | 0.0508 | PASS |
| FRESHNESS | {'schedule': 2.6177697711520724e-06, 'stats': 2.619955274793837e-06, 'injuries': 2.621346049838596e-06, 'market': 2.8336710400051543e-06} | PASS |
| INJURY_RISK | 0.0 | PASS |
| LIQUIDITY | spread=0.03999999999999998 OI=500 | PASS |
| LUCK_BAND | 0.911 | PASS |
| PROVENANCE | False | FAIL |
| RISK_LIMITS | units=2 used_today=0 dup=False | PASS |
| SAMPLE_MC | n=20000 stderr=0.0033 | PASS |

### Signal 8 — KXNCAAM-SEED-GLKPA (NCAA men's basketball moneyline, Pacific Current @ Great Lakes Whitecaps, 2026-12-28)
| Gate | Value | Passed |
|---|---|---|
| AGREEMENT | 0.0779 | PASS |
| CONCENTRATION | 0.0 | PASS |
| EDGE_EV | 0.0037 | FAIL |
| FRESHNESS | {'schedule': 2.6177697711520724e-06, 'stats': 2.619955274793837e-06, 'injuries': 2.621346049838596e-06, 'market': 2.8336710400051543e-06} | PASS |
| INJURY_RISK | 0.0 | PASS |
| LIQUIDITY | spread=0.040000000000000036 OI=500 | PASS |
| LUCK_BAND | 0.906 | PASS |
| PROVENANCE | False | FAIL |
| RISK_LIMITS | units=0 used_today=0 dup=False | FAIL |
| SAMPLE_MC | n=20000 stderr=0.0033 | PASS |

## What the gates teach (rejected-signal analysis)
- **PROVENANCE always fails in seed mode** — expected; it is the anti-hallucination guard and is what must never be loosened.
- **RISK_LIMITS blocks 5 signals** — mostly because projected units = 0 (edge_pct <= min). That is correct de-risking, not a defect.
- **LIQUIDITY blocks 4 signals** — prop markets in seed mode carry spread=0.060 (max 0.06 inclusive) with OI=120; only 120-contract OI is the binding constraint relative to the 50-OI minimum at spread at the boundary. These need real liquidity data before they can be traded.
- **EDGE_EV blocks 5 signals** — projected EV after fees is negative or below the $0.03 minimum for most signals. Negative EV = reject, always.
- **AGREEMENT blocks 2 signals** — the NFL moneyline (disagreement 0.386 > 0.15) is the clearest case of estimator disagreement de-staking.

## Counterfactual (what WOULD happen at the model probability)
- Signal 1 (KXNRA-SEED-AUREMP-AUR): units=0, price=$0.58, model p=0.573 → EV $-0.0236/contract, no projected units (edge <= min)
- Signal 2 (KXNRA-SEEDP001-PROP): units=0, price=$0.51, model p=0.197 → EV $-0.3306/contract, no projected units (edge <= min)
- Signal 3 (KXNRA-SEEDP002-PROP): units=4, price=$0.51, model p=0.631 → EV $0.1036/contract, projected PnL at units 4 ≈ $8.08
- Signal 4 (KXNRA-SEEDP025-PROP): units=0, price=$0.51, model p=0.001 → EV $-0.5263/contract, no projected units (edge <= min)
- Signal 5 (KXNRA-SEEDP026-PROP): units=5, price=$0.51, model p=0.775 → EV $0.2473/contract, projected PnL at units 5 ≈ $24.23
- Signal 6 (KXNFL-SEED-MTNSUM-MTN): units=0, price=$0.61, model p=0.552 → EV $-0.0747/contract, no projected units (edge <= min)
- Signal 7 (KXNRA-SEED-HARLAK-HAR): units=2, price=$0.47, model p=0.538 → EV $0.0508/contract, projected PnL at units 2 ≈ $2.13
- Signal 8 (KXNCAAM-SEED-GLKPA): units=0, price=$0.66, model p=0.679 → EV $0.0037/contract, no projected units (edge <= min)