# REJECT-SIGNAL REVIEW — 60be4fd6

**REVIEW SECTION — no gate-decision defect confirmed.**

- Reviewed: **37** stored REJECT signals with at least 8 passing gates.
- Complete ten-gate profiles: **37/37**.
- Failed hard gate: **37/37**.
- Stored reason/gate mismatches: **0**.
- Confirmed gate-decision defects: **0**.
- Source SHA-256 unchanged: `bc3412df77acd961e7a7930c3b9e5354100b7900c51bac6ef37b05602367c9fc`.

## Conclusion

Each selected row has 8/10 passing gates **and** a failed hard gate. Therefore the stored REJECT is consistent with the canonical BET policy; these rows are not executable signals. The 25 synthetic sports rows fail PROVENANCE by design. The 12 demo market-slate rows fail RISK_LIMITS.

## Open review question

For the 12 demo rows, the stored RISK_LIMITS detail is generic and does not identify which risk subcondition failed. Preserve explicit authentication, execution-readiness, daily-cap, and duplicate-order evidence before interpreting the rejection as strategy quality.

## Row evidence

| Signal | Profile | Passed | Failed gates | Hard failure | Source | Reason matches gates |
|---:|---|---:|---|---|---|---|
| 3 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 5 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 7 | sports | 8/10 | agreement, provenance | provenance | SEED_SYNTHETIC | yes |
| 11 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 13 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 15 | sports | 8/10 | agreement, provenance | provenance | SEED_SYNTHETIC | yes |
| 19 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 21 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 23 | sports | 8/10 | agreement, provenance | provenance | SEED_SYNTHETIC | yes |
| 27 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 29 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 31 | sports | 8/10 | agreement, provenance | provenance | SEED_SYNTHETIC | yes |
| 35 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 37 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 39 | sports | 8/10 | agreement, provenance | provenance | SEED_SYNTHETIC | yes |
| 43 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 45 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 47 | sports | 8/10 | agreement, provenance | provenance | SEED_SYNTHETIC | yes |
| 51 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 53 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 55 | sports | 8/10 | agreement, provenance | provenance | SEED_SYNTHETIC | yes |
| 59 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 61 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 75 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 77 | sports | 8/10 | liquidity, provenance | provenance | SEED_SYNTHETIC | yes |
| 98 | market_slate | 8/10 | edge_ev, risk_limits | risk_limits | kalshi_demo | yes |
| 99 | market_slate | 8/10 | edge_ev, risk_limits | risk_limits | kalshi_demo | yes |
| 109 | market_slate | 8/10 | edge_ev, risk_limits | risk_limits | kalshi_demo | yes |
| 137 | market_slate | 8/10 | agreement, risk_limits | risk_limits | kalshi_demo | yes |
| 138 | market_slate | 8/10 | agreement, risk_limits | risk_limits | kalshi_demo | yes |
| 141 | market_slate | 8/10 | edge_ev, risk_limits | risk_limits | kalshi_demo | yes |
| 143 | market_slate | 8/10 | edge_ev, risk_limits | risk_limits | kalshi_demo | yes |
| 149 | market_slate | 8/10 | edge_ev, risk_limits | risk_limits | kalshi_demo | yes |
| 151 | market_slate | 8/10 | agreement, risk_limits | risk_limits | kalshi_demo | yes |
| 153 | market_slate | 8/10 | agreement, risk_limits | risk_limits | kalshi_demo | yes |
| 159 | market_slate | 8/10 | edge_ev, risk_limits | risk_limits | kalshi_demo | yes |
| 160 | market_slate | 8/10 | agreement, risk_limits | risk_limits | kalshi_demo | yes |

## Limits

- Offline historical snapshot only; no exchange, official-final, live-price, or credential verification.
- No rows were changed, no orders were placed, and no live state was accessed.

Machine-readable evidence: `REJECT_REVIEW__sh-60be4fd6__2af54e8789c3017d.json`.
