# LIMITATIONS & FLAGGED FOR MANUAL REVIEW

> **PAPER-ONLY WALK-FORWARD RESEARCH — NO ORDERS PLACED.**
> Synthetic fixtures are mechanism tests, not official statistics, live quotes, verified demo fills, or evidence of profitable betting. Verified-demo performance is reported separately and is zero in this harness.

Strategy: `SH-STRAT-005-walkforward-calibration-v1`
Pre-registration SHA-256: `d8a842ed69743e7617d2a93a834ab7a9b2852b4ffce0f193c2b9edbdfb06cfd8`
Execution policy: **PAPER_ONLY_NO_ORDERS**
Ledger verification: **{'ok': True, 'entries': 104, 'first_bad_seq': None}**

These items do not block offline research. They block any claim of verified live performance.

| Area | Limitation / irregularity | Required review or next step |
|---|---|---|
| Execution | This session placed no Kalshi demo order and has no verified demo fill. | Run the existing read-only auth workflow in Actions; canonical order claims remain with their owners. |
| Provenance | All walk-forward observations are synthetic fixtures with seed-fixture URLs. | Replace only with official, hashed, timestamped inputs; never relabel fixtures as official. |
| Authentication | Sandbox cannot list GitHub Actions secrets and cannot reach Kalshi demo hosts. | Inspect the sanitized Actions artifact and issue #37/#20; do not print or commit private keys. |
| Calibration | Margin SDs, Pythagorean exponents, fatigue, injury replacement, and fee rate are assumptions. | Re-estimate on official out-of-sample data before live use. |
| Coverage | NBA/NFL/NCAA universes are declared, but this harness does not fetch official NFL/NCAA feeds. Crypto, elections, politics, tech/science, mentions, economics, commodities, finance, companies, perps, invest, and culture markets are not ingested here. | Wire verified official feeds through the claimed data-ingestion scope; no probability or trade is claimed for uncovered categories. |
| Weather/news | Fixture revisions and price moves have no verified news attribution. | Join NWS actuals/forecast revisions and official news links before causal claims. |
| Parlays | No verified player game logs were supplied, so 9-of-10 parlays are not priced. | Add official player game logs and measured rho before publication. |
| Canonical code | Other agents own canonical gates/client/pipeline files; this session did not modify them. | See issue #89 and handoffs for import/registry issues requiring integration review. |
| Small samples | Paper ROI and rankings are descriptive, not statistically reliable live evidence. | Require held-out samples and pre-registration before promotion or pruning. |

## Flagged for Review

- Stored historical artifacts may contain mixed synthetic, paper, simulated, and demo labels; they must be audited independently before reuse.
- No claim is made that a historical order ID is a current verified fill.
- The repository-wide generated registry and canonical import issues are integration handoffs, not silently repaired here.
