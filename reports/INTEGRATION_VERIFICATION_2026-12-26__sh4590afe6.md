# INTEGRATION VERIFICATION — 2026-12-26 (session arena/4590afe6, Issue #136)

Integration-agent verification pass over canonical `main` @ `22c7188`.
Scope claimed in Issue #136; claimed scopes of parallel agents (#90/#95/#97/
#102/#104/#105/#116/#118/#122/#123/#125/#127) were **not** modified — their
defects were reproduced read-only and handed back with file:line evidence.

## Headline numbers (verified from `data/savehumanity.db`, read-only)

| Metric | Value |
|---|---|
| Signals logged | 193 (12 BET, 181 REJECT) |
| BET gate floor | min 8/10 passed — ≥75% rule holds for every BET |
| Trades | 10 (8 resting, 2 closed via exits; PnL −$1.25 / +$0.66) |
| Settled trades | **0** (no finalized settlements yet — ROI/recall still unmeasurable) |
| Max trade size | 0.25 units (1-unit cap respected) |
| Price ticks | 573,413 (573,155 `kalshi_demo`, 26,228 tickers) |
| Markets ingested | 26,227 |
| ≥$0.10 moves today | 3,924 raw; 993 excluding empty-book artifacts (0.00→0.995) |
| Tests (canonical suite) | 568 collected; 1 pre-existing failure (stale registry hash, fixed below) |

## Ranked tables

### Best performing trades (realized, canonical DB)
No settled trades exist, so realized-PnL ranking is over the two exit-closed
trades only — explicitly not a strategy ranking (n=2).

| Rank | Trade | Ticker | Exit reason | PnL $ |
|---|---|---|---|---|
| 1 | 2 | KXNBAGAME-26DEC25OKCMIN-OKC | THESIS_INVALIDATED | +0.66 |
| 2 | 1 | KXNBAGAME-26DEC25PHILAL-LAL | HARD_STOP (≤50% of entry) | −1.25 |

### Best performing event types
Not rankable: 0 settled trades in every category; all 10 trades are NBA
moneyline (SH-STRAT-005 v1). Any ordering today would be noise. The canonical
`reports/RANKINGS.md` signal-EV ranking (top real ticker:
KXNBAGAME-26DEC25PHILAL-LAL, EV $0.239/ctr at $0.02 — the trade that later
HARD_STOP exited) is the honest interim view.

## Defect reproduction audit (read-only; owners in parentheses)

| Issue | Verdict on main@22c7188 | Evidence |
|---|---|---|
| #108 SYN picks in settled PnL (#123) | **Present, dormant** (0 settled) | `savehumanity/reports.py:51-53` `_trade_stats` sums all `status='settled'` trades with no provenance join; same in `_category_ranking` :64-70. Pinned by xfail test in `tests/test_integration_verification__sh4590afe6.py`. |
| #109 3,000 contracts @ $0.005, no ORDER_ATTEMPT settle guard (#123) | **Present historically; code gap remains** | `data/LEDGER.jsonl` seq 82-84: units=1.5 (v1 ladder), 3000 ctr @ $0.005 NO-side, status DRY_RUN (nothing sent). `savehumanity/staking.py:contracts_for_units` has no price floor / contract cap: `contracts_for_units(0.25,10,0.005)=500`. Pinned by xfail test. |
| #110 Kalshi DEMO 403 geo-restriction (#123) | **Unverifiable from sandbox** (egress blocked) | Corroborated in DB: `limitations_log` rows show HTTP 403 `Trading_is_not_currently…` on orders for signals #140 (TORORL-TOR) and #176 (LACIND-LAC) — correctly produced no trade rows. |
| #111 invalid_price on $0.5450-class prices (#123) | **Present as silent rounding** | Callers do `round(price*100)` (`pipeline.py:653`, `market_slate.py:586`, `exits.py:122`): $0.545 → 54¢ ("0.5400" on the wire, `kalshi_client.py:270`). EV is computed at $0.545 but the order is priced $0.54 — price-integrity bug regardless of Kalshi's tick rule. |
| #95 gate taxonomy duplication (#95/a386f1d1 in PR) | Not touched | Duplicates still visible (`validation.py` vs `gates.py`); owner has an open PR. |
| Registry integrity test (#90) | **Fixed by this session's regen** | 1 stale hash (`data/live_tracker_status.json`) made `h9c4e2a7b803__test_data_integrity.py` fail. Regenerated (integration duty); PR #91 owner should rebase. |

Minor flagged (no owner needed): `savehumanity/price_tracker.py:29-35`
computes `mid` twice (cents branch immediately overwritten by dollars
branch) — dead first computation; harmless while callers pass dollars.

## Live-source probes (this sandbox, 2026-12-26 ~21:25Z)

Sandbox egress is allowlisted to GitHub/PyPI hosts only. All of these
returned empty/`000` — documented, not retried endlessly:

- `external-api.demo.kalshi.co/trade-api/v2/markets` — unreachable
- `demo-api.kalshi.co/trade-api/v2/markets` — unreachable
- ESPN NBA scoreboard (`site.api.espn.com`) — unreachable
- NWS alerts (`api.weather.gov`) — unreachable
- `https://bendiggity33-byte.github.io/SaveHumanity/` — unreachable from sandbox

GitHub-API-verifiable facts instead:

- **GitHub Pages is enabled**: `build_type=workflow`, html_url
  `https://bendiggity33-byte.github.io/SaveHumanity/`. Latest `main` pages
  run was cancelled after 1s (run 52010638081); last successful deploy
  51871553104 (2026-12-25). Branch dashboard publishes on merge via
  `.github/workflows/pages.yml` (push to main, `docs/**`).
- **Secrets presence cannot be listed** with this token (403 on
  `actions/secrets`); verify via the demo-auth-check workflow. Last
  successful auth-check run: 51864616220 (~21h before this pass);
  subsequent runs cancelled by the parallel-agent run pile-up.
- **50+ workflows** exist on main (Issues #71 consolidation still open);
  canonical cycle is `4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml`.

## What this session shipped

1. `reports/DAILY_SLATE_2026-12-26__sh4590afe6.md` — today's 5 NBA
   moneyline games × 2 sides with bid/ask/mid/last USD, today's tick
   counts, first/last mid, day range, latest tick UTC and
   **seconds-to-close**; plus all 65 signals for today's games with
   gate counts (4 BETs incl. TOR 10/10 whose order 403'd) and the
   ≥$0.10 move aggregates. Generator: `scripts/daily_slate_snapshot__sh4590afe6.py`
   (stdlib, DB read-only, reusable for any date).
2. `tests/test_integration_verification__sh4590afe6.py` — 7 tests
   (5 passing: gate floor + unit cap, no settled SYN, dashboard links,
   registry-except-volatile, slate generator; 2 xfail pinning #108/#109).
3. Registry + `SUPREME_MASTER_RESEARCH_LINKS.md` regeneration (integration outputs).
4. This report + `SESSION_LOG__sh4590afe6.md` + PROJECT_BOARD entry.

## Flagged for review (unverified items needing human eyes)

1. **0 settled trades after 193 signals** — the self-improvement loop has no
   outcome labels yet. Until finals verify and settle, every ROI/ablation
   claim is provisional. (Owners: settlement path + #97 provenance policy.)
2. **BET signals #140/#176 produced no trades** (403 order failures logged in
   `limitations_log`). Correct accounting, but the pipeline reports "BET"
   at decision time; execution failure should surface in the trade report
   header count. (#123)
3. **Silent tick rounding** (#111) can shift effective price by up to $0.005
   vs the EV-priced signal — penny-edge strategies are exactly where this bites.
4. **Pages deploy on main was cancelled** (1s) at last attempt; the site may
   be serving the 2026-12-25 artifact. Next main push touching `docs/**`
   should re-deploy; verify the URL in a browser.
5. **KALSHI secrets presence unconfirmed** from this token (403). Owner action
   from Issues #20/#30/#37 stands until an auth-check run goes green.
6. `price_tracker.record_tick` dead cents-branch (see above).

## Questions whose answers most increase performance (this session's additions)

1. **Why 0 settlements?** Trace one resting trade (e.g. CHAATL-CHA, game to
   final 2026-12-26→27) from official finals → verified score → settlement
   row. The exact missing link (finals ingest? verification flag? settle
   job not scheduled?) determines whether Tier-A provenance can ever bet.
2. **Does the 403 order failure rate correlate with game proximity?**
   Join `limitations_log` 403 timestamps to seconds_to_close of the ticker:
   if failures cluster near tip, geo/market-closed windows need a
   pre-flight market-status gate instead of post-hoc logging.
3. **What fraction of ≥$0.10 moves are real (993/3,924 today) after the
   empty-book fix (PR #96)?** Recompute the artifact share on tomorrow's
   feed; if still >50%, the move detector — not news — is the bottleneck.
4. **Tick rounding materiality:** recompute EV at *rounded* order prices for
   all 12 BET signals; count how many flip EV≤0. That number sizes #111.
5. **Registry volatility:** should `data/savehumanity.db` and
   `data/live_tracker_status.json` be excluded from the strict registry
   test (as this session's test does)? Every agent-run currently risks a
   red suite on main for a non-code change.

Canonical open questions (15, with instrumented tests) remain in
`reports/OPEN_QUESTIONS.md`.
