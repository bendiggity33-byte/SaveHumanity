# sh_030118ca — Integration request (shared outputs)

This session produces session-scoped artifacts (`sh_030118ca/`). The
integration agent (issue #5 / arena-0ce80721) is responsible for the
shared SUPREME_MASTER_RESEARCH_LINKS.md / dashboard / docs tree.

## Request (manual)
- [ ] Merge / link `sh_030118ca/docs/*` into shared `docs/` (or keep session-scoped).
- [ ] Add `sh_030118ca/` entries to `SUPREME_MASTER_RESEARCH_LINKS.md`.
- [ ] Surface the dashboard (`sh_030118ca/dashboard/index__0305cb68b5cb9325.html`) in the shared Pages deployment.
- [ ] Confirm the read-only auth check workflow passes on first Actions run (this session could not run it; sandbox blocked).
- [ ] Confirm KALSHI_KEY_ID / KALSHI_PRIVATE_KEY exist as repo secrets before first demo trade.

## Files to link (session-scoped)
| File | Purpose |
|------|---------|
| `sh_030118ca/docs/methodology__400a27d0831c8e2e.md` | Scientific method |
| `sh_030118ca/docs/validation_gates_design__06ed5fe9bbce6a5c.md` | 10 gates + 75% rule |
| `sh_030118ca/docs/kalshi_demo_integration__d48da6c9b15ce5d2.md` | Verified demo integration |
| `sh_030118ca/docs/limitations_log__d6eb2bd909e42f47.md` | Limitations & manual review |
| `sh_030118ca/docs/weather_markets_investigation__da20b9939e370228.md` | Weather investigation |
| `sh_030118ca/docs/parlay_sizing_report__042a366a741a1968.md` | 1-unit sizing + parlay pricing |
| `sh_030118ca/docs/pre_registration_template__7a9d6dcc77e4204e.md` | Pre-registration template |
| `sh_030118ca/docs/sports_event_analysis_report__ae8d28478b3b5a60.md` | Sports event analysis |
| `sh_030118ca/docs/trade_analysis_framework__c24babfc8924452b.md` | Per-trade analysis framework |
| `.github/workflows/sh_030118ca_read_only_auth_check.yml` | Read-only auth check |
| `sh_030118ca/README_session__2e063223c7910822.md` | Session entry doc |
