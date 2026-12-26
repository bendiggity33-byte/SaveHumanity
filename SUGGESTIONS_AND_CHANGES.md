# Suggestions, tests & change log

Rule: a suggestion is *tested*, then implemented or removed — with the evidence
recorded here. Nothing enters the gate policy on vibes.

| # | Suggestion | Test | Verdict |
|---|---|---|---|
| S1 | Publish disagreement |A−B| as headline, blend underneath | Offline seed run: disagreement correctly ranks confidence tiers (0.07→B/C vs 0.15→C) and halves/quarters units via sizing penalty. | **Implemented** (simulation, estimators, dashboard). |
| S2 | Pin HCA to measured home-win rate | Unit: HCA>0 at 58.5% NBA rate (≈2.7pts), 4.6pts at 66% WBB rate; never fit. | **Implemented**. |
| S3 | Refuse |luck z|>2 leans | Gate G6 + tests. | **Implemented**. |
| S4 | 1-unit confidence sizing (½-Kelly, disagreement-penalized, 0.25u steps, ≤3u) | Unit tests incl. negative-EV → 0u. | **Implemented**. |
| S5 | Parlay: print ρ-adjusted price AND naive product | Seed parlay: naive 76.38¢ vs adjusted 76.44¢ with explicit `assumed-zero` flag. | **Implemented**; measured-ρ path activates with real co-hit logs. |
| S6 | Market-anchored prior weighted by OOS log-loss | Unit test: 25-history case weights model >0.5. | **Implemented** (uncalibrated flag until n≥20 settled). |
| S7 | Pure-Python signing fallback (no cryptography dependency) | RFC 8032 vector + OpenSSL PSS verification of generated RSA key. | **Implemented & verified**. |
| S8 | Tamper-evident ledger (publish pre-tip, verify post-settlement) | Unit test: hash edit detected; live seed run chain verified (6 entries). | **Implemented**. |
| S9 | Tighten gates to 9/10 when disagreement >0.15 | Needs ≥100 settled live trades to measure corr(disagreement, win). | **Queued** — standing question #3 in every report. |
| S10 | Closing-line-value entry timing (wait for better price if CLV model predicts drift) | Needs price-time ticks from live-tracking workflow first. | **Queued** — tick collection is live in code/workflows. |
| S11 | Weather: enter only on revision-stable forecasts (<1.5°F/h) | Needs NWS+Kalshi live overlap (Actions). Code + strategy frozen. | **Queued for first live slate**. |
| S12 | Always-on WS host (24/7) replacing 5-min polls | Platform limit L6; dispatch-mode WS implemented. | **Removed from Actions design**; revisit if a host is provided. |

## Change log
- 2026-12-25 — Initial end-to-end build (session claim: issue #1). Stdlib-only core:
  dual Ed25519/RSA-PSS signing, Kalshi demo REST+WS clients, ESPN/BRef/injury/NWS feed
  adapters with provenance, two-estimator simulation, 10-gate policy at 75% (8/10),
  1-unit sizing, pre-registration, tamper-evident ledger, settlement from verified
  finals, analytics/report/dashboard/master-links, 5 GitHub Actions workflows.
  Verified locally: 12 unit tests pass; seed pipeline settles 3 paper trades
  (2W/1L synthetic) with ledger chain OK. No real-money path exists in code.
| S13 | Migrate order placement to CreateOrder V2 (`/portfolio/events/orders`) | Official-docs verification 2026-12-25 + unit tests pinning bid/ask mapping, dollar-string price, idempotency | **Implemented** (canonical client/exits/mock; legacy-body assertion test updated) |
| S14 | Live ingest must continue past Kalshi auth failure | Regression test: failing balance client still runs official sports ingest | **Implemented** (removed early return in `_live_ingest`) |
| S15 | Market upsert must preserve game linkage | Regression test: `game_id/market_kind` survive re-ingest | **Implemented** (ON CONFLICT DO UPDATE; duplicate ingest deleted) |
| S16 | LIQUIDITY gate: 1e-9 epsilon on spread<=limit (cent spreads computed as ask-bid floats stored 0.06000000000000005 and failed a $0.06 limit) | Evidence: 44 rows in DB validation_gates (2026-12-26 snapshot via deep_analysis); unit tests pin artifact passes / 0.061 still fails in both validation evaluators | **Implemented & tested** (savehumanity/validation.py; tests/test_deep_analysis__sh3907b619.py). Twin float comparison in gates.py G09 flagged for #95 owner, not changed here. |
| S17 | RISK_LIMITS semantics: a 0-unit plan (EV below first priced tier) currently fails the hard gate, double-counting EDGE_EV's root cause (135/177 failures, 105 near-miss rejects affected in attribution) | Quantified by deep_analysis gate ablation; decision replay NOT yet run | **Queued — needs pre-registered -v3 semantics + owner sign-off.** Replay stored signals under both semantics; BET/REJECT outcomes must be identical, only pass fractions/reasons may change. Never edit frozen specs in place. |
| S18 | Kalshi series->category coverage: extend prefix map from ingested demo titles (Other was 40.76% of 26,219 markets) | deep_analysis category_coverage: remapped Other = 1.15%; regression tests pin NBA/NFL/NCAA mappings unchanged | **Implemented & tested** (savehumanity/config.py; stored rows self-heal on next ingest via upsert category refresh). Remaining ~1.15% = KXQUICKSETTLE novelty + city-suffix snow long tail. |
| S19 | Read-only deep_analysis as a standing cycle step (gate ablation + Wilson-CI rankings + calibration + time-price buckets) | Runs in ~2s over 640,941 ticks; DB opened mode=ro (hash-unchanged test) | **Implemented & tested** (savehumanity/deep_analysis.py). Recommend wiring into the canonical daily workflow by the #71 consolidation owner; not added here to avoid workflow-scope overlap. |
