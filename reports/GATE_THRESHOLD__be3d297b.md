# Gate threshold evaluation (be3d297b)

Counterfactual, in-sample. Held to settlement at the recorded price, net of taker fee.
Not executed trades; not out-of-sample validated (see limits).

Resolved signals: **63** over **10** gates. Payload `8091cc419f388473`.

## Configured rule

`min_gate_fraction = 0.75` -> at least **8/10** gates (n=25, net $0.52 on $9.48, ROI 0.0549, p=0.8249, DIRECTIONAL (small n)).

## Thresholds 50% and 100%

- 50% (>= 5/10): n=63, ROI -0.0506
- 100% (>= 10/10): n=1, ROI -1.0

## Every cutoff

| min gates | n | wins | net P&L | ROI | p | verdict | early-half ROI (n) | late-half ROI (n) |
|---:|---:|---:|---:|---:|---:|---|---|---|
| 1 | 63 | 31 | -1.6524 | -0.0506 | 0.6538 | RANKED (not significant) | -0.0539 (31) | -0.0475 (32) |
| 2 | 63 | 31 | -1.6524 | -0.0506 | 0.6538 | RANKED (not significant) | -0.0539 (31) | -0.0475 (32) |
| 3 | 63 | 31 | -1.6524 | -0.0506 | 0.6538 | RANKED (not significant) | -0.0539 (31) | -0.0475 (32) |
| 4 | 63 | 31 | -1.6524 | -0.0506 | 0.6538 | RANKED (not significant) | -0.0539 (31) | -0.0475 (32) |
| 5 | 63 | 31 | -1.6524 | -0.0506 | 0.6538 | RANKED (not significant) | -0.0539 (31) | -0.0475 (32) |
| 6 | 63 | 31 | -1.6524 | -0.0506 | 0.6538 | RANKED (not significant) | -0.0539 (31) | -0.0475 (32) |
| 7 | 53 | 24 | -2.1067 | -0.0807 | 0.5326 | RANKED (not significant) | -0.0857 (25) | -0.0764 (28) |
| 8 | 25 | 10 | 0.5204 | 0.0549 | 0.8249 | DIRECTIONAL (small n) | 0.0834 (13) | 0.0279 (12) |
| 9 | 9 | 4 | 1.2371 | 0.4478 | 0.3788 | NO EVIDENCE | 0.5229 (7) | 0.261 (2) |
| 10 | 1 | 0 | -0.4270 | -1.0000 | — | NO EVIDENCE | — (0) | -1.0 (1) |

## Limits

- In-sample only: the resolved sample is too small for a true out-of-sample test.
- The early/late split is a temporal pseudo-holdout, not validation evidence.
- Counterfactual, held-to-settlement, net of taker fee; not executed trades.
