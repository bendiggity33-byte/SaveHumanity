# Session log — arena/2a16c81d-savehumanity (2026-12-25)

Claim: #81 (scope: Issue #23 verification research, branch-local files only).
Base: 60adf511c36c162a8d890187e7d3d2c1d9dc3f99.

## Done
- Baseline: 393 tests passed (`.venv`, created this session; system python is externally-managed).
- Claimed Issue #23 research portion on #81 without touching #63/#68-owned files.
- Re-verified CreateOrder V2 payload vs official Kalshi docs (endpoint, bid/ask, string
  count/price YES-terms, TIF, STP, client_order_id spec, flat response, signature path).
- Verified live proof already committed: auth artifact 2026-12-25T21:32:34Z (authenticated)
  and execution canary 2026-12-25T22:16:17Z (1-contract V2 order placed + cancelled on demo).
- Verified official fee schedule (taker 0.07·C·P·(1−P), maker 0.0175 designated-only,
  centicent rounding); pinned per-100 table in tests; found KXINX multiplier 0.5 and
  demo-vs-prod NBA fee_type divergence via live series GETs.
- Audited every configured series ticker against the live demo catalogue (23 + candidates):
  dead: KXNRA, KXNFL, KXNCAAM, KXCOMPANY, KXSPX, bare KXHIGH/KXPRECIP/KXWIND;
  wrong-scope futures: KXNBA, KXNCAAF, KXNCAAWB; collision: KXLOW (Lowe's KPI);
  unverified: KXPRES, KXPRIM, perps. Replacements verified live (…GAME series, KXHIGHNY/KXLOWNY).
- Captured live demo price×time snapshot (NBA Dec 29 + NYC weather Dec 26) with
  seconds-to-close. Demo books thin (OI 0–26) — liquidity gate would refuse all.
- Fresh seed cycle (temp DB): 8 signals / 0 bets / 0 settled, provenance hard gate by design.
  Generated reports/dashboard churn reverted (integration agent owns shared outputs).
- Found broken import at base: `savehumanity.gates` → `RiskConfig` missing from `config.py`
  (also breaks `savehumanity.analysis`); canonical pipeline unaffected (uses validation.py).
  Logged as H2 for #63/PR #77 which touches gates.py.
- Added `tests/test_kalshi_payload_audit__sh2a16c81d.py`: 21 passed + 2 xfailed handoffs
  (lookalike demo host H1, KXLOW collision H5). Full suite: 414 passed, 2 xfailed, 3 xpassed.
- Wrote `reports/KALSHI-PAYLOAD-FEE-SERIES-AUDIT__sh2a16c81d.md` (verdict, payload table,
  fees, live snapshot, series table, seed evidence, injury in-game gap design, H1–H8 handoffs).

## Not done / blocked (by design or sandbox)
- No new signed demo call from sandbox: egress allowlist + no secrets in env. Live auth/canary
  proof is from Actions artifacts; secrets presence confirmed via committed sanitized artifact.
- No code edits to kalshi_client/gates/config/staking/pipeline (owned by #63/#68) — handoffs only.
- Weather precip/wind city tickers, election series, perps: unverified — flagged, discover in-season.
- 46-workflow consolidation (#71) untouched: overlaps #68 canonical-cycle scope.

## Verification
- `python -m pytest tests/` → 414 passed, 2 xfailed, 3 xpassed.
- Seed pipeline run → 8 signals, 0 bets (temp DB /tmp/sh2a16_seed.db, not committed).
- Series/price verdicts: public demo GETs retrieved 2026-12-25 (URLs in audit report §9).
