# 13 — 🚩 Flagged for review (does not block publication)

| ID | Item | Source / evidence | Action for reviewer |
|---|---|---|---|
| F1 | VERIFY_LIVE: V2 order payload field names/price format against first authenticated demo response | Public docs 2026 (docs/08); sandbox cannot reach Kalshi | Run auth-check workflow, then one dry-run→live demo order; paste response here |
| F2 | VERIFY_LIVE: stats.nba.com leagueDashTeamStats JSON shape + scheduleLeagueV2 filename variant | docs/09; cloud-IP blanking documented by nba_api community | Confirm in refresh workflow logs; adjust templates if needed |
| F3 | Arena coordinates approximate (travel gate) | data/arena_coordinates.csv verification_status column | Verify vs official arena pages, flip to VERIFIED |
| F4 | Interpretation: "allow up to 75% gates" = *at least* 75% must pass | docs/02 note | Confirm or set GATE_PASS_FRACTION env |
| F5 | Interpretation: hashed filenames = hashed export set; canonical names kept for Pages/tooling | docs/05 L10, hashname.py | Confirm; export via `hashname.export_hashed` |
| F6 | NFL/NCAA official feeds not yet wired (NBA path complete) | docs/05 L7, docs/09 | Assign owner (docs/07) |
| F7 | G05 luck evaluated on home team; side-team refinement proposed (S-001) | docs/02, docs/06 | Approve for prereg v2 |
| F8 | Kalshi series tickers seeded from public docs; live `/series` discovery is truth | config.py SERIES_BY_CATEGORY | Reconcile on first live collect run |
| F9 | Sample-mode dashboard/report in repo are SYNTHETIC (labelled) until first live/files run in CI | pipeline mode_note | Replace by CI run; never cite sample ROI as performance |
| F10 | SUPREME_MASTER links point at `main` paths that exist only after this branch merges/PR | master links doc | After merge, re-verify every link (script in docs/07 workflow) |
| F11 | Legacy `roi_rank__sh6cae3694` fingerprint changed to exclude live-DB file hashes (numbers-only, as its docstring states). Recomputed numbers were identical before/after; only `db_sha256`/`finals_sha256`/timestamps differed. | arena/ebcf8c39 diff of `data/roi_rankings__sh6cae3694.json` | Reviewer: confirm the numbers-only fingerprint is the intended contract. The canonical reproduce path is `signal_roi --verify` (input + result fingerprints). |
| F12 | Sandbox cannot reach Kalshi, sports-data, or NWS hosts (outbound allowlist is github/npm/pypi only). No new live or demo market data was collected in arena/ebcf8c39; ROI tables reflect the committed DB as of 2026-12-29T13:18Z. | sandbox network policy | Live collection runs in GitHub Actions (`h2f9a7c3d15__roi_ranking.yml` every 6 h). Check that workflow's run before reading new numbers. |
| F13 | Top individual-signal ROI table is dominated by 31 distinct tickers across 16 games (63 signals), so rows are not independent. | `savehumanity/roi_tables.py` §8 | Treat per-signal ranking as descriptive only until n ≥ 30 distinct markets. |
