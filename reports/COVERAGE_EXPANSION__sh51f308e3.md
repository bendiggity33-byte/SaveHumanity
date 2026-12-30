# Coverage expansion & trade-position reconciliation — arena/51f308e3-savehumanity

- **Date:** 2026-12-30 (UTC)
- **Session:** arena/51f308e3-savehumanity (this branch)
- **Scope:** expand sport coverage to NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby; reconcile trades placed by other agents against their positions; do not hedge positions; recommended changes.
- **Method:** read-only audit of the committed canonical DB (`data/savehumanity.db`, `mode=ro`, no order path, no network calls, no secrets), plus offline code inspection. **No order was placed, cancelled, closed, or simulated by this session.** Kalshi DEMO only; keys are not stored in this repo and were not used or printed.

---

## 1. Repo review — what is canonical vs frozen

- **Canonical package** (`savehumanity/`): config/gates/sizing, Kalshi demo client + signing, Monte-Carlo simulation, market slate + pipeline, reports. CI (`.github/workflows/ci.yml`) runs the pytest suite + offline seed-pipeline smoke run.
- **Frozen session packs** (per `REPO_MAP.md`): `src/`, `savehumanity_*`, `sh_*/`, `arena_*/`, `system/`, `strategies*/`, `research/`, `sessions/`, `registry/`, `tools/`, `scripts/` — read-only archaeology; new work belongs in `savehumanity/`.
- **Shared outputs** (`reports/`, `docs/`, `file_registry.json`, `file_manifest.json`, ledger DBs) are bot-regenerated every ~15 min by scheduled cycles and must not be overwritten in a feature PR except for files this session owns.
- **Key gates today:** 10-gate evaluation, `hard_gates` (PROVENANCE, RISK_LIMITS) + slate-only AGREEMENT hard gate; market-slate requires both `PROVENANCE` and `RISK_LIMITS` + `EDGE_VS_MARKET`/`EDGE_EV` hard gates (`market_hard_gates`), standardized 1-unit sizing, `max_contracts_per_trade=500`.
- **Honest status:** only one strategy (`SH-STRAT-005-…-v2`) has settled non-seed signals; ROI is negative at n=51 (−5.2%/−5.1%); no group is Bonferroni-significant. Coverage is effectively NBA-only (see §4).

## 2. Trade-position reconciliation (other agents' live positions)

**All 32 stored trades reconciled** (read-only; `trades` table + `signals`/`validation_gates`):

| State | Count | Open units | Cost basis |
|---|---:|---:|---:|
| Open (executed + resting) | 27 | 9.75 units | $92.22 |
| Closed (5, realized P&L +$5.95: +8.96, +0.66, −1.25, −0.08, −2.34) | 5 | — | — |

Same-event open positions (4 events, 3.75 units, $35.80 cost):

| Event | Open trades | Net outcomes | Classification |
|---|---|---|---|
| KXNBAGAME-26DEC29MIADAL | 12 (MIA yes ×10, 0.5u, exec), 18 (DAL no ×5, 0.25u, rest), 19 (MIA yes ×5, 0.25u, rest) | MIA ×3 | **Over-concentration** — one club at 3 sizes (1.00u total) |
| KXNBAGAME-26DEC31ORLIND | 16 (ORL yes ×10, 0.5u, exec), 22 (ORL yes ×5, 0.25u, exec) | ORL ×2 | **Over-concentration** — 0.75u |
| KXNBAGAME-26DEC29CHIATL | 31 (ATL yes ×4, 0.25u, rest), 32 (CHI no ×4, 0.25u, rest) | ATL ×2 | **Over-concentration** — 0.50u |
| KXNBAGAME-26DEC29LACIND | 14 (LAC yes ×40, 1.0u, exec), 29 (IND yes ×9, 0.25u, rest), 30 (LAC no ×9, 0.25u, rest) | LAC vs IND | **Opposite-net-outcome conflict** — same event bet long on both clubs (1.50u), the hedge-type position the owner explicitly asked to avoid |

Correlating-position failures found (all from the integrated cycle `SH-9531E0EA-integrated-cycle-v1`):
- **10 of 27 open trades** were placed against stored **REJECT** slate signals (the slate evaluator's own verdicts). The cycle re-evaluated with fabricated clean inputs (`exposure_after_fraction=0.0`, `duplicate_open_order=False` hardcoded), which bypassed the duplicate/exposure gates and placed orders the slate had rejected.
- **7 of 27** were placed on the **opposite side** of their stored signal (e.g. trade 18 vs signal 213, trade 30 vs signal 320: DAL `no` against a stored DAL `yes`; LAC `no` against stored LAC `yes`) — placed against the gate verdict *and* against the signal's side.
- 2 trades (18/19) and 4 trades (31/32, 22) duplicate a position an existing strategy already holds (MIADAL, CHIATL, ORLIND).

**No order was placed, cancelled, or closed by this session.** The conflicting and duplicated positions above require the owner to close or align them (e.g. reduce the LACIND opposite-net exposure, close the duplicate ORLIND/CHIATL holds). The only correct fix is an owner act on the exchange or the signal path — do not fix by opening another order.

**Root cause fixed in this session** (`savehumanity/cycle__sh9531e0ea.py`): the placement block now (a) skips stored-REJECT slate signals, (b) passes real open-event exposure (~$92.22 → 0.09) and a same-event `duplicate_open_order` to the gates, so the re-evaluation cannot fabricate a clean portfolio state. The slate path (`market_slate.emit_signal`) already did this correctly; this makes the integrated cycle honest. See §6.

## 3. Code changes (what was changed, verified offline)

| File | Change |
|---|---|
| `savehumanity/collectors.py` | `SPORT_MAP["NHL"] = ("hockey", "nhl")` — single-league ESPN code feed segment. |
| `savehumanity/market_slate.py` | `GAME_SERIES_LEAGUE["KXNHLGAME"] = "NHL"`; `CODE_FEED_SPORT["NHL"] = "NHL"`. Slate stays honest on failure (skips with reason). |
| `savehumanity/cycle__sh9531e0ea.py` | Exposure/dup fix + stored-REJECT re-entry block + `event_ticker` carried into the candidate query. |
| `savehumanity/league_coverage__sh8ad98666.py` | 13-league coverage map (5 existing + 8 targets); same-event open-exposure classification (over-concentration vs opposite-net conflict vs ambiguous); data-driven findings (no more hardcoded NF/NCAA dependency, no hardcoded "4 leagues"). |
| `tests/test_league_coverage__sh8ad98666.py` | Exact-league-set assertion updated to the expanded set. |
| `tests/test_coverage_expansion__sh51f308e3.py` | 10 new offline tests (league map, NHL wiring, exposure classification, cycle no-re-entry on stored-REJECT / open same-event, fresh-BET sanity). |

`file_registry.json` was surgically refreshed for the 6 changed/added files (`savehumanity/*.py`, 2 `tests/*.py`); no other files were touched, no full rebuild.

## 4. Coverage expansion — status per target sport

| Sport | Stored markets | Two-sided % | Games | Signals | Verdict | Slate support |
|---|---:|---:|---:|---:|---|---|
| NHL | 3,465 (18 series, `KXNHLGAME` 30) | 0.1% | 0 | 0 | blocked | **yes** (code feed added) |
| Soccer | 2,357 (18 GAME series: La Liga/Serie A/Bundesliga/UAPL/...) | 2.8% | 0 | 0 | blocked | audit-only |
| Tennis | 218 (`KXITFMATCH`, `KXITFWMATCH`, `KXITFSETWINNER`, `KXITFWSETWINNER`, doubles) | 1.8% | 0 | 0 | blocked | audit-only |
| Cricket | 70 (`KXT20MATCH`, `KXODIMATCH`, `KXWT20MATCH`) | 0.0% | 0 | 0 | blocked | audit-only |
| Golf | **0** | — | 0 | 0 | blocked | audit-only |
| MMA | **0** | — | 0 | 0 | blocked | audit-only |
| Boxing | **0** | — | 0 | 0 | blocked | audit-only |
| Rugby | **0** | — | 0 | 0 | blocked | audit-only |

**Findings**
- **NHL** — 30 `KXNHLGAME` markets exist; the slate now parses them through the same sourced-code-feed path as NBA/NFL/NCAA/NCAAF. It is safe-fail: if the ESPN `hockey/nhl` feed is unavailable or the codes cannot be sourced, the slate skips NHL honestly with reason `"no sourced club-code map for league"` — the game never gets invented. Two-sided book share is 0.1% (3/3,465) — NHL books are barely liquid; gates will not pass without deeper markets.
- **Soccer** — 18 club-style GAME series across distinct leagues (`KXUAEPLGAME`, `KXLIGAMXGAME`, `KXSERIEAGAME`, `KXBOTOLAGAME`, ...). A single ESPN slug cannot cover all of them, and inventing a generic `"Soccer"` ESPN mapping would fabricate codes. Honest: audit-only. To enable the slate, one per-league code feed (e.g. ESPN `soccer/eng.1`, `soccer/esp.1`, ...) and one `GAME_SERIES_LEAGUE` entry per verified series is required.
- **Tennis** — parseable events (`KXITFMATCH-26DEC25MATBOO` → 2 player codes, 6 chars) but no ESPN club-code feed exists for players; would be a guess. Audit-only. Note the tennis series are *two-player* (not club-vs-club), which the slate's `split_codes` machinery does not model.
- **Cricket** — event tickers carry an embedded time segment (`KX...26DEC280130...`) that the canonical regex `([A-Z]{4,8})$` does not match (codes contain digits). Also two-team, but the slate's parse would need a cricket-specific event parser. Audit-only.
- **Golf, MMA, Boxing, Rugby** — **zero stored demo markets**. Slate/audit support beyond a zero-row row, without the risk of inventing prefixes, would violate this repo's evidence standard (every `series_categories` prefix is verified against stored demo-DB row titles). Reported as 0-coverage. When demo series appear, add two things: (1) a `series_categories` prefix verified against stored titles, (2) a games/market row for that series (or a deliberate audit-only row).

## 5. Recommended changes (prioritized)

1. **Owner action (now):** close or align the 4 same-event exposures in §2 (LACIND is the only conflict/hedge; the other 3 are over-concentration). Do not open new orders until the net exposure is aligned. *Owner: project lead / Kalshi DEMO account holder.*
2. **Harden the integrated cycle** (done): stored-REJECT re-entry block + honest exposure/dup gate. Optional further: same-event opposite-net conflict detection hard-gate in `evaluate_market_gates` (a duplicate-event check already exists at `market_slate._open_position_in_event` — the integrated cycle now also uses it).
3. **NHL first:** let the next live cycle attempt NHL with the new slate support (NHL: `hockey/nhl` ESPN code feed + 30 `KXNHLGAME` markets). Track `slate.created`/`skipped` in the cycle summary; expect `no sourced club-code map` or `club codes ambiguous` skips until the feed is sourced.
4. **Per-league soccer slate rollout** (one league per change): ESPN per-league `soccer/<league>` feed + one verified `GAME_SERIES_LEAGUE` entry per series; no generic "Soccer" ESPN mapping.
5. **Cricket parser** (`_EVENT_RE` extension for time-embedded segments) + `GAME_SERIES_LEAGUE` entries for `KXT20MATCH`/`KXODIMATCH`/`KXWT20MATCH` once an official two-player/two-team code feed is sourced; same standard as tennis.
6. **Golf/MMA/Boxing/Rugby**: no action until demo series exist; then a single verified `series_categories` prefix per verified series, audit-row only (no slate until a games source exists).
7. **Coverage governance**: keep every frozen session pack untouched; all new work in `savehumanity/`; shared artefacts regenerated by the integration cycle only.
8. **Finance/fees reality check**: `fee_rate=0.07` is an assumption; before enabling NHL/Soccer to the slate, verify the published Kalshi fee schedule at runtime (the repo keeps this as a flagged item, not a fix).

## 6. Verification performed (offline)

| Check | Result |
|---|---|
| `pytest tests/` (full) | PASS — 0 failures, 1 known skip |
| `ruff check savehumanity/` | PASS — all checks |
| `pytest tests/test_coverage_expansion__sh51f308e3.py tests/test_league_coverage__sh8ad98666.py tests/test_cycle__sh9531e0ea.py tests/test_market_slate_signals__sh685652bf.py tests/test_slate_decided_guard__sh0a49a1c5.py tests/test_collect_scoreboard.py` | PASS — 59 tests |
| `pytest tests/h9c4e2a7b803__test_data_integrity.py tests/test_integration_verification__sh4590afe6.py` | PASS — registry current |
| League-coverage audit (read-only, 13 leagues) | 13 leagues audited; NHL/Soccer/Tennis/Cricket = audit-only; Golf/MMA/Boxing/Rugby = 0 markets; readiness: NBA partial (23 BETs); all other 12 leagues blocked (0 stored BET signals) |
| Trade-position reconciliation | 32 trades: 27 open (9.75u, $92.22), 5 closed (+$5.95); 10 open on stored-REJECT signals; 4 same-event exposures (1 conflict + 3 over-concentration) |

## 7. Provenance & limitations

- All audit numbers are frozen at stored timestamps (`data/savehumanity.db`, 2026-12-30). No live API calls were made by this session; the Kalshi demo account state could have changed since the last committed DB. The open exposure figures must be reconciled against the live account by the owner (e.g. via `GET /portfolio/positions` or the exchange UI) before any position action.
- The league-coverage module is a session artifact extended in place (`league_coverage__sh8ad98666`) rather than a clean-slate module — kept deliberately so existing tests and artefacts remain valid.
- Slot-gates/readiness verdicts are directional: a league "blocked" verdict means *zero prior BET signals/games in the stored DB*, not that the league cannot be enabled.
- No secrets were printed, stored, or transmitted. Keys remain in GitHub Actions secrets only per `SECURITY.md`; this session used no API key.

---

## Appendix — merge note (2026-12-30)

`main` absorbed the parallel sports-expansion work from arena/145520e3 (PR #408)
and arena/6a0f7ee3 (PR #404, session sh6a0f7ee3) mid-session: `savehumanity/sports_coverage.py`
(registry), `config.py` categories (incl. KXPGATOUR→Golf, KXWODIMATCH/KXSIXKINGSMATCH),
`estimators.MARGIN_SD`, `sports_data.ESPN_TIERB_LEAGUES`, `market_slate` NHL slate
eligibility and the cross-agent `position_block_reason` anti-hedge guard on both
emit paths — plus the cycle-level integration (PR #404): BET-only placement gate,
side-correlation on the emit path, event-level same-event dedup, stored-event
integrity, and real open-exposure handling in `cycle__sh9531e0ea.py`. This branch
merges on top of that work.

What this branch still owns (not duplicated, not in #408/#404):
- The league-coverage audit extends to 13 leagues (8 target + 5 existing) with
  a same-event open-exposure classifier (over-concentration vs opposite-net
  conflict vs ambiguous-net) and data-driven findings (no hardcoded league lists).
- Honest zero-market reporting for Golf/MMA/Boxing/Rugby and research-only,
  no-slate outcomes for Soccer/Tennis/Cricket (none of these series pass the
  slate's sourced-2-leg-club-code machinery, so none are silently forced through).
- The stored-REJECT guard semantics in this session's branch tests
  (`tests/test_coverage_expansion__sh51f308e3.py`): the stored slate signal
  remains the placement gate — a stored REJECT is never re-entered — which is
  how the #404 BET-only gate is exercised end-to-end here.

The NHL ESPN segment is `("hockey", "nhl")`, per the main-branch expansion (#408).
