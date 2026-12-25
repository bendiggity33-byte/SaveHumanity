# LIMITATIONS & MANUAL REVIEW LOG

Every limitation is logged rather than blocking the run. Send corrections back and they will be applied.

| Area | Issue | Impact | Next step |
|------|-------|--------|-----------|
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
