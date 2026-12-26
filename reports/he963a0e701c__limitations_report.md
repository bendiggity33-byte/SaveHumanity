# LIMITATIONS & MANUAL REVIEW LOG

Every limitation is logged rather than blocking the run. Send corrections back and they will be applied.

| Area | Issue | Impact | Next step |
|------|-------|--------|-----------|
| order_execution | ESPN-401873145 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401873144 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401873142 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401873149 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401873150 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401873152 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401915453 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401874423 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401874427 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401874429 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401923399 order rejected: 409 {"error":{"code":"order_already_exists","message":"order already exists"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| market_slate | Live demo slate built: 27 priced games from Kalshi demo + ESPN | Trades are evaluated on real demo markets with real official inputs. | Series coverage is logged per league in the live slate file. |
| duplicate_prevention | ESPN-401873145 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401873144 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401873142 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401873149 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401873150 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401873152 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401915453 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874423 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874427 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874429 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401923399 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| market_slate | Live demo slate built: 27 priced games from Kalshi demo + ESPN | Trades are evaluated on real demo markets with real official inputs. | Series coverage is logged per league in the live slate file. |
| duplicate_prevention | ESPN-401873145 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401873144 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401873149 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401873150 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401873152 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401915453 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874423 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874427 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874429 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401923399 already traded | No second order placed. | Fingerprint + game ledger check. |
