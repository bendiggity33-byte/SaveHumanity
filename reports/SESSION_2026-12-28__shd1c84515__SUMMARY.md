# Session arena/d1c84515-savehumanity — summary (Issue #256)

- Scope: isolated, read-only research cycle. No canonical logic edits, no DB writes, no orders.
- New: `savehumanity/session_analysis__shd1c84515a7b3c9e2.py` (gate replica/ablation, rankings,
  1-unit repricing via canonical ladder, time×price, daily slate, weather split real-vs-seed,
  9-of-10 Gaussian-copula parlay engine, S1 stale-resting guard) + 8 tests (SYN fixtures labelled).
- Headline (DB snapshot 2026-12-28T05:53:43Z): replica 193/193 decisions; closed PnL -$0.59/2 trades;
  standardized repricing = actual (all Low 0.25u); flip-PROVENANCE +30 / flip-RISK_LIMITS +56 BETs,
  drop-any-gate +0; median 1 tick/ticker; 89.7% of >=$0.10 moves NO_NEWS_FOUND; 0 real weather rows;
  S1 flags 7 resting trades; ledger OK (672).
- Live: Kalshi DEMO public markets (KXNBAGAME x4) + ESPN NBA scoreboard fetched via fetch tool;
  sandbox bash egress TLS-blocked (curl 35 to kalshi/espn/weather.gov) — logged, not silently skipped.
- Flagged: no verified finals in DB; no demo orders placed this session (no sandbox credentials;
  canonical live dispatch from feature branch avoided per #182); SUPREME master-links rewrite left
  to integration owner (file_registry.json regenerated here for the test invariant).
- Main report: reports/SESSION_2026-12-28__shd1c84515__TRADE_ANALYSIS.md
- Dashboard: dashboard/shd1c84515a7b3c9e2__index.html
