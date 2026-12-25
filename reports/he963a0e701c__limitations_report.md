# LIMITATIONS & MANUAL REVIEW LOG

Every limitation is logged rather than blocking the run. Send corrections back and they will be applied.

| Area | Issue | Impact | Next step |
|------|-------|--------|-----------|
<<<<<<< HEAD
| market_slate | Live demo slate built: 0 priced games from Kalshi demo + ESPN | Trades are evaluated on real demo markets with real official inputs. | Series coverage is logged per league in the live slate file. |
| market_slate | Live markets matched no usable games (team stats or prices missing) | Seed slate used instead; the provenance gate will fail accordingly. | Check the join diagnostics in data/h2b8d4f6a013__live_slate.json. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
=======
>>>>>>> origin/main
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| market_slate | Live demo slate built: 12 priced games from Kalshi demo + ESPN | Trades are evaluated on real demo markets with real official inputs. | Series coverage is logged per league in the live slate file. |
| order_execution | ESPN-401873152 order rejected: 410 {"error":{"code":"deprecated_v1_order_endpoint","message":"Please switch to the V2 endpoints","details":"https://docs.kalshi.com/api-reference/orders/create-order-v2"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401915453 order rejected: 410 {"error":{"code":"deprecated_v1_order_endpoint","message":"Please switch to the V2 endpoints","details":"https://docs.kalshi.com/api-reference/orders/create-order-v2"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401874423 order rejected: 410 {"error":{"code":"deprecated_v1_order_endpoint","message":"Please switch to the V2 endpoints","details":"https://docs.kalshi.com/api-reference/orders/create-order-v2"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| order_execution | ESPN-401923399 order rejected: 410 {"error":{"code":"deprecated_v1_order_endpoint","message":"Please switch to the V2 endpoints","details":"https://docs.kalshi.com/api-reference/orders/create-order-v2"}} | The pick is sealed in the ledger but no position exists on the exchange; it is labelled unexecuted. | Adjust order payload/price and re-run; the fingerprint prevents a duplicate. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| market_slate | Live demo slate built: 12 priced games from Kalshi demo + ESPN | Trades are evaluated on real demo markets with real official inputs. | Series coverage is logged per league in the live slate file. |
| duplicate_prevention | ESPN-401873152 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401915453 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874423 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401923399 already traded | No second order placed. | Fingerprint + game ledger check. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
<<<<<<< HEAD
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| kalshi_demo | No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime | Orders are recorded as simulated demo orders, clearly labelled; no network auth attempted. | Actions workflow injects the secrets and runs the read-only auth check first. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| duplicate_prevention | SEED-NFL-1001 already traded | No second order placed. | Fingerprint + game ledger check. |
=======
| official_data_refresh | One or more official sources were unreachable or unverified; seed fallback used. | Freshness/provenance gate blocks dependent trades on this run. | Re-run the refresh job; check source URLs and egress. |
| data_collection | Official endpoints unreachable from this runtime; labelled seed slate used | Simulations run on seed inputs (provenance=seed), so the data_freshness_provenance gate fails as designed. | GitHub Actions job (network egress to official sources) re-runs the same pipeline with live pulls. |
| backtest | 26 historical games replayed and settled offline (labelled replay) | Provides settled outcomes for hypothesis testing; rows are tagged replay=True and are never presented as live performance. | Live rows accumulate in the demo ledger each scheduled run. |
| market_slate | Live demo slate built: 28 priced games from Kalshi demo + ESPN | Trades are evaluated on real demo markets with real official inputs. | Series coverage is logged per league in the live slate file. |
| duplicate_prevention | ESPN-401873152 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401915453 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401874423 already traded | No second order placed. | Fingerprint + game ledger check. |
| duplicate_prevention | ESPN-401923399 already traded | No second order placed. | Fingerprint + game ledger check. |
>>>>>>> origin/main
