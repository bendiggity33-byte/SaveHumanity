# LIMITATIONS & MANUAL REVIEW LOG

Every limitation is logged rather than blocking the run. Send corrections back and they will be applied.

| Area | Issue | Impact | Next step |
|------|-------|--------|-----------|
| duplicate_prevention | ESPN-401874423 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874427 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874429 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401923399 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
