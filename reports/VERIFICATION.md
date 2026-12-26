# Verification Report — branch `arena/e9ea5b8e-savehumanity`

Mechanical checks only; anything unverifiable offline is listed, not assumed.

## 1. Ledger hash-chain: PASS (count=4, head=8e431e1468793e11…, broken=[])

## 2. Pre-registration freezes
- SH-FULLGAME-EDGE v1.0.0: PASS db_digest=5fe7492ab2e1 code_digest=5fe7492ab2e1 frozen_files=['SH-FULLGAME-EDGE.v1.0.0.5fe7492ab2e1.json']
- SH-PROP-9OF10 v1.0.0: PASS db_digest=8f9ad5f548a1 code_digest=8f9ad5f548a1 frozen_files=['SH-PROP-9OF10.v1.0.0.8f9ad5f548a1.json']
- SH-FULLGAME-EDGE-XLEAGUE v1.0.0: PASS db_digest=0544ae657b24 code_digest=0544ae657b24 frozen_files=['SH-FULLGAME-EDGE-XLEAGUE.v1.0.0.0544ae657b24.json']
- SH-WEATHER-FCST v1.0.0: PASS db_digest=33bb4abfef79 code_digest=33bb4abfef79 frozen_files=['SH-WEATHER-FCST.v1.0.0.33bb4abfef79.json']
- SH-PARLAY-COPULA v0.1.0: PASS db_digest=78656012f4b1 code_digest=78656012f4b1 frozen_files=['SH-PARLAY-COPULA.v0.1.0.78656012f4b1.json']

## 3. Workflows YAML
- kalshi-demo-pipeline.yml: PASS name='Kalshi Demo Research Pipeline' triggers=['workflow_dispatch', 'schedule']
- kalshi-tick-collector.yml: PASS name='Kalshi Price-Time Tick Collector' triggers=['workflow_dispatch', 'schedule']
- pages.yml: PASS name='Publish dashboard to GitHub Pages' triggers=['push', 'workflow_dispatch']

## 4. Master links coverage
- files on disk: 52; missing from master links: none
- HTTP link check skipped (run with --check-links; requires pushed branch).

## 5. Code invariants
- Demo hosts only: PASS (https://external-api-read.demo.kalshi.co/trade-api/v2, https://external-api.demo.kalshi.co/trade-api/v2)
- Gate count: 10 (expected 10): PASS

## Verdict: PASS — all hard checks green