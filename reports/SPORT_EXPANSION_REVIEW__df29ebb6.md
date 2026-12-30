# Sport-Expansion Review — NHL / soccer / tennis / golf / MMA / cricket / boxing / rugby

**Session:** `arena/df29ebb6-savehumanity` (branched from `162f06e89c56` of `main`)
**Date:** 2026-12-30
**Purpose:** review the repo, look into expanding coverage to the eight sports above, and report recommended changes. This is a **research-only** report. No order was placed, cancelled, or hedged; no DB row was modified; no shared file was edited.

**Method.** All numbers below are measured from the committed databases (`data/savehumanity.db` + `data/savehumanity.sqlite3`), opened read-only after a DB-hash check (`data/savehumanity.db` md5 `6278ed42…` before/after this audit). No secrets are in this report beyond what is already public in the repo.

---

## 1. Coordination status (read first)

This scope is **already claimed** on the GitHub Issues board. Before doing anything I checked the board; the board is the coordination surface (per `AGENT_COORDINATION.md`).

| Issue | Branch | State | Owns |
|---|---|---|---|
| #376 | `arena/688f5eaf-savehumanity` (un-pushed) | `status:needs-review`, agent-claimed | `sport_coverage.py` registry, config.py waves, collectors SPORT_MAP, estimators priors, tests |
| #377 | `arena/b682dfa8-savehumanity` (pushed, unmerged) | `status:needs-review`, agent-claimed | `position_guard_b682dfa8.py`, pipeline hunk (event-direction guard), auditor script, audit report |
| #386 | `arena/71904ce6-savehumanity` (un-pushed) | agent-claimed, created ~session start | Same ask: coverage expansion (distinct module name) + trades↔positions audit |

**What this session did:** research + evidence only. No shared file was edited or written to (`config.py`, `collectors.py`, `estimators.py`, `kalshi_markets.py`, `pipeline.py`, `market_slate.py` are owned by the claims above and **were not touched**). The rows and numbers below are for the owners / the integrator to consume. Nothing here is a replacement for #376/#377; where an owner is named, that owner is the one who should implement it.

**Net effect for #376/#377 owners:** this document is a cross-check. Numbers agree with #377's pushed report (7× SIGNAL_MISMATCH, 2× DUPLICATE_EXPOSURE — updated here with the trades added since, §6). #377's un-merged `pipeline.py` hunk (event-direction guard) and #376's registry remain the correct place for the implementation; do not re-implement them here.

---

## 2. API key / credential check (DONE — confirmed secure)

| Check | Result |
|---|---|
| Key material tracked in git (`*.pem`, `*.key`, `.env*`) | **None.** `.gitignore` covers `.env`, `.env.*`, PEM/key material; the tracked key-pair reference is GitHub Actions secrets (`KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`, env-injected at runtime) |
| Hard-coded secret strings | **Zero.** `grep -ri "KALSHI_PRIVATE_KEY:"` across the tree: only `.github/workflows/*.yml` (false-positive: PEM framing inside strings), `savehumanity/arena_d6aa/config.py` (an empty-string default), and docs. Doc-level hits are framing code / placeholders like `-----BEGIN PRIVATE KEY----- …` |
| PEM bodies in tracked docs/`*.md`/`*.py` | All `BEGIN … PRIVATE KEY` hits are either code-built PEM framing (`savehumanity/signing.py`, `savehumanity/kalshi_client.py`, research packs) or doc placeholders (`...`) — **0 real key bodies**, as confirmed independently by the 2026-12-29 repo review (#1) and the security review #322a3fd6 |
| Live DEMO credentials in the sandbox | **Absent by construction.** This session has no `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` in its environment; the sandbox is also not connected to the DEMO API (verified by absence, not by a failed call) |
| Real-money guard | `config.ALLOW_REAL_MONEY = False`; clients refuse non-demo hosts |

No credential rotation or hardening action is needed from this session; the existing `tests/test_repo_security_hygiene.py` + `SECURITY.md` are the durable guard. If you want an extra mechanism, the follow-up is a CI hygiene gate that refuses any configured `KALSHI_KEY_ID` env var whose value differs from the repo's declared demo convention — out of scope here (owned by #361/#358).

---

## 3. Repo review state (baseline)

| Check | Result |
|---|---|
| Tracked files / tree size | 2,757 files, **~437 MB**; `data/` 257 MB (committed on purpose for scheduled-cycle state), `docs/` 44 MB, `research/` 25 MB, `reports/` 15 MB |
| Canonical package | `savehumanity/` (2.5 MB) — CI runs it; `tests/` (130 tests) |
| Tests | Focused coverage-adjacent tests run green here (23/23 on `test_league_coverage__sh8ad98666.py` + `test_sim_coverage__shc90b98dd.py` under a fresh local pytest venv). The live CI gate remains `ci.yml` — do not rely on a local subset as a merge signal |
| DB | `data/savehumanity.db` + `data/savehumanity.sqlite3` committed; DB unchanged by this session (md5 before/after match) |
| `.venv` | Created locally for the focused test run; ignored (`.venv/` in `.gitignore`); **not** part of the change |
| Largest artifacts / watch | `data/sh8b3f2a9c_8753329b_time_price.jsonl` ~77 MB (Tracked) — GitHub's 100 MB/file limit |

---

## 4. Sport coverage — measured state (demo DB evidence)

All figures below are direct counts from `data/savehumanity.db`, filtered by the configured category mapping in `savehumanity/config.py` (`series_categories`, `categorize_series`). **Title evidence is cited per series; titles were read from the stored `markets` title column — none are invented.**

### 4.1 At-a-glance

| Sport | The target series in demo DB | Stored markets | Category mapping | Games/simulations/signals/trades | Pipeline wiring (SPORTS_FULLGAME_SERIES, resolution ingest) |
|---|---|---|---|---|---|
| **NHL** | `KXNHLGAME` (30), `KXNHLSPREAD` (120), `KXNHLTOTAL` (177), `KXNHLTEAMTOTAL` (270), `KXNHL1P/2P/3P` (~240), `KXNHLGOAL` (735), `KXNHLPTS` (536), `KXNHLAST` (419), `KXNHLFIRSTGOAL` (387), … ~19 series | **3,465** | **Mapped** (`KXNHL` → "NHL") | **0** games · **0** simulations · **0** signals · **0** trades · 0 team_stats rows | **Not** in `SPORTS_FULLGAME_SERIES`; resolution ingest covers only `KXNBA/KXNFL/KXNCAA*` — no sweep |
| **Soccer** | ~100+ `KXEPL*` / `KXENGNL*` / `KXEFL*` / `KXSERIEA/B*` / `KXUAEPL*` / `KXSAUDIPL*` / `KXISRPL*` / `KXSCOTTISHPREM*` / `KXBOTOLA*` / `KXALEAGUEW*` / `KXIDNSL*` / `KXLIGAMX*` / `KXARGLNB*` / `KXSERIECGAME` / `KXVLEAGUE1*` / … | **2,357** | **Mapped** (~20 soccer prefixes; `KXSERIECGAME` is **unmapped** — stored rows fall to `Other`) | **0** games · **0** simulations · **0** signals (encrypted esports series is `Esports`-labelled, correctly NOT soccer) · **0** trades | **Not** in `SPORTS_FULLGAME_SERIES`; **not** in resolution ingest |
| **Tennis** | `KXITFMATCH` (80), `KXITFWMATCH` (58), `KXITFSETWINNER` (24), `KXITFWSETWINNER` (24), `KXITFDOUBLES` (12), `KXITFWDOUBLES` (20) | **218** | **Mapped** (`KXITF` → "Tennis") | **0** games · **0** simulations · **0** signals · **0** trades | **Not** in `SPORTS_FULLGAME_SERIES`; not in resolution ingest. Note tennis is stored under `KXITF` (ITF = International Tennis Federation); the `KXSIXKINGSMATCH` (2 rows) series title (Alexander Zverev / Novak Djokovic) is tennis-flavoured but was left `Other` — needs a title-verified decision |
| **Cricket** | `KXT20MATCH` (36), `KXODIMATCH` (22), `KXWT20MATCH` (12) | **70** | **Mapped** (`KXT20MATCH` → "Cricket", `KXODIMATCH` → "Cricket", `KXWT20` → "Cricket") | **0** games · **0** simulations · **0** signals · **0** trades | **Not** in `SPORTS_FULLGAME_SERIES`; not in resolution ingest |
| **Golf** | `KXPGATOUR` (1, title "Masters Tournament: Brooks Koepka wins") | **1** | **Unmapped** — stored rows fall to `Other` | **0** games · **0** simulations · **0** signals · **0** trades | **Not** in `SPORTS_FULLGAME_SERIES`; not in resolution ingest |
| **Rugby** | `KXPREMMATCH` (4, titles "Northampton Saints wins", "Harlequin FC wins", "Bristol Bears wins", "Gloucester wins" — English rugby-league competition) | **4** | **Unmapped** — stored rows fall to `Other` | **0** games · **0** simulations · **0** signals · **0** trades | **Not** in `SPORTS_FULLGAME_SERIES`; not in resolution ingest |
| **Boxing** | `KXBOXING` (8, titles "Jean Carlos Vargas wins", "Daiya Kira wins", "Kazuto Ioka wins", "Reymart Gaballo wins", "Alex Santisima Jr. wins" …) | **8** | **Unmapped** — stored rows fall to `Other` | **0** games · **0** simulations · **0** signals · **0** trades | **Not** in `SPORTS_FULLGAME_SERIES`; not in resolution ingest |
| **MMA** | **No series found in the demo DB.** (Checked for `KXUFC*`, `KXMMA*`, `KUFC*`, `KXMMA*`, `KXTAE*`, `KXBELLATOR*`, `KXBOXING*`: only `KXBOXING` matched.) | **0** | **No evidence** — no 1 row to verify titles against | — | — |

**Key structural gaps (not by sport):**

1. **Pipeline wiring is NBA/NFL/NCAA-only.** `SPORTS_FULLGAME_SERIES` in `kalshi_markets.py` fetches `KXNBAGAME`, `KXNFLGAME`, `KXNCAAFGAME`, `KXNCAAMBGAME`, `KXNCAAWBGAME`. Nothing for NHL/Soccer/Tennis/Cricket/Golf/Boxing/Rugby. The demo universe is crowded out anyway: `kalshi_markets.fetch_open_markets` global listing hits its 20-page cap (see limitations log, id 207-221, repeated "market listing truncated at 20 pages").
2. **Resolution ingest** is the frozen sports set in `kalshi_markets.py` — plus `WEATHER_RESEARCH_SERIES[:14]`, non-sports research, politics, mentions, culture. NHL/Soccer/Tennis/Cricket are treated as "stored, never watched".
3. **Category labels** are evidence-based but inconsistently applied: NHL and Tennis/Cricket are mapped; Golf/Rugby/Boxing/MMA/Soccer's `KXSERIECGAME` are `Other`; `KXESOCCERGAME` is `Esports` (deliberately so — E-soccer is not soccer, and the label is honest).
4. **Win/loss/standings/points models** (`estimators.py`) have `MARGIN_SD` / `PYTH_EXPONENT` / `INJURY_MINUTES_FACTOR` regimes for NBA/NFL/NCAA only — NHL/Soccer/Rugby/Cricket/Tennis/Golf/Boxing/MMA all fall through the default. Their draws, multisport, set-structured, format-specific mechanics (soccer draw/OT, tennis sets, cricket totals, golf field) are structurally different enough to need their own model families, not a flat `MARGIN_SD` reuse.
5. **Market-slate** (`market_slate.py`) requires `SPORT_MAP` in `market_slate.py` — currently `NBA/NFL/NCAA-M/NCAA-W/NCAA-FB`. Only those leagues have `CODE_FEED_SPORT` ESPN mapping and slate fetching.
6. **Collector SPORT_MAP** (`collectors.py`, `SPORT_MAP` and header strings) — ESPN Tier-B segments are `NBA/NFL/NCAAF/NCAAMB/NCAWB` only. `"Other"` sports do not even have ESPN feed segments in evidence.
7. **No `games`/`team_stats`** rows exist for any of the eight target sports — there is nothing for an NHL/soccer/tennis/cricket/golf/MMA/boxing/rugby sports profile to bind to today. **Coverage is "stored as markets" only**, not "modeled / signaled / placed".

**On MMA specifically:** no markets, no series, no titles — the demo universe does not yet carry MMA. This is a **fact of the data, not a neglect**. A coverage-expansion plan can only wire it **after** real series are observed in the demo listing or the official Kalshi series list; inventing a ticker or guessing ESPN segments would be fabrication and is explicitly forbidden in this repository's evidence standard ("a wrong name returns 0 rows, never wrong rows"). Recommend: wait for discovery (dynamic `/events` category discovery, which `kalshi_markets.discover_category_series` already supports) or an explicit owner rule before any MMA wiring.

---

## 5. Trades ↔ positions correlation audit (fresh, 2026-12-30)

**Shape of the population.** 32 trades in `trades`; every trade has a signal (`signals.id`) and a `kalshi_order_id`; 0 orphans. All trades are NBA (0 non-NBA). Two distinct strategies place trades: `SH-STRAT-005-market-slate-neutral-fullgame-v1/v2` (pipeline) and `SH-9531E0EA-integrated-cycle-v1` (integrated cycle, re-evaluates stored signals fresh each cycle). The integrated-cycle trades are **the trades the current session has not placed itself** — freshly placed by another agent.

### 5.1 Trade ↔ signal linkage

| Check | Result |
|---|---|
| Trade signals missing (`signals.id` not in DB) | **0** |
| Trades with `kalshi_order_id` | **32 / 32** |
| Trades on REJECT signals (stored signal decision = REJECT) | **12** — ids 18, 20, 21, 22, 23, 24, 27, 28, 29, 30, 31, 32 |
| Trades on BET signals | **20** — ids 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,19,25,26 |
| BET signals with no trade (order failed, per limitations log) | **4** — 140, 176, 253, 270 |
| `sig 212` → two trades (12 executed, 19 resting) | duplicate exposure, see §5.2 |

The 12 REJECT-off trades are placed by the integrated cycle, which re-evaluates gates fresh on each candidate and then places the order. The stored signals and the trade's order plan disagree because: (a) the cycle flips `side = "yes" if model_prob >= 0.5 else "no"`, which gives the stored YES-side signal a "no"-side trade; (b) stored signal gates record the *original* evaluation's hard-gate failures (LIQUIDITY, SAMPLE_MC, FRESHNESS) — the cycle's fresh evaluation may pass them (market age changed; the gates are re-read with fresh market liquidity). That is a **design property, not a bug** per se; the consequence is correctness: the order is placed off a risk-gate verdict that disagrees with the recorded signal record — and, worse, the cycle's `_open_position_in_event` is not used (dedup is by `client_order_id`, **not** by event direction), which is exactly the leak this repo's own #377 audit flagged.

### 5.2 Event-direction exposure (the "do not hedge" check)

Each event's net exposure (contracts paying $1 per) is computed from the sides held. Binary binary-event. BET-on vs REJECT-off is the signal-side linkage; this section aggregates **exposure** by event.

| Event | Legs (trade → suffix-team side → outcome) | Net exposure | Classification |
|---|---|---|---|
| 26DEC28MINDEN | T11 MIN yes (14 ct, closed, +8.96) · T24 DEN yes (13 ct, closed, −2.34) | MIN 14 · DEN 13 | **Complementary pair, both closed** — hedge-like position at placement time (#377 audit counts as 0 hedges because both settled) |
| 26DEC29CHIATL | T31 ATL yes (4 ct, resting) · T32 CHI no (4 ct, resting) | **ATL 8** · CHI 0 | **Duplicate same-direction exposure** — not a hedge, but redundant |
| 26DEC29LACIND | T14 LAC yes (40 ct, executed) · T29 IND yes (9 ct, resting) · T30 LAC no (9 ct, resting) | LAC 40 · IND 18 | Opposite-side pair (native bets) **+ duplicate** on IND side (9+9=18); not a hedge, but not a single coherent position |
| 26DEC29MIADAL | T12 MIA yes (10 ct, executed) · T18 DAL no (5 ct, resting) · T19 MIA yes (5 ct, resting) | **MIA 20** · DAL 0 | **Duplicate same-direction** (10+5+5=20); signal 212 placed twice with two different client_order_ids |
| 26DEC31ORLIND | T16 ORL yes (10 ct, executed) · T21 IND no (5 ct, closed −0.08) · T22 ORL yes (5 ct, executed) | **ORL 20** · IND 0 | **Duplicate same-direction** (10+5+5=20); trade 22 is REJECT-off (§5.1) |
| 27JAN03MEMORL | T20 MEM no (4 ct, resting) | ORL 4 | Single trade; REJECT-off |
| 26DEC31MIAOKC | T23 MIA no (4 ct, resting) | OKC 4 | Single trade; REJECT-off |
| 26DEC30PHIPHX | T27 PHI no (4 ct, resting) | PHX 4 | Single trade; REJECT-off |
| 26DEC29HOULAL | T28 HOU yes (4 ct, resting) | HOU 4 | Single trade; REJECT-off |
| single-event events (one leg each) — BET-on or REJECT-off per §5.1 | T1 (closed) · T2 (closed) · T3 (executed) · T4 (executed) · T5 (executed) · T6 (executed) · T7 (executed) · T8 (executed) · T9 (executed) · T10 (executed) · T13 (executed) · T15 (executed) · T17 (executed) · T20 (resting) · T23 (resting) · T25 (executed) · T26 (executed) · T27 (resting) · T28 (resting) | — |

**BET-on vs REJECT-off totals:** 20 trades on BET signals (T1–T17 BET-on, T19, T25, T26) · 12 trades on REJECT signals (T18, T20, T21, T22, T23, T24, T27, T28, T29, T30, T31, T32) — see §5.1.

**On hedging, plainly:** no currently-open event carries both complementary outcomes in a single strategy (no live YES-A/YES-B hedge). The MINDEN pair (§5.2) is the only complementary both-sides position in table, and it is already closed — a history fact, not a live risk. No trade was placed to close a position or reduce risk by hedging. This session placed **no** hedge or offset, and **left all resting/executed positions exactly as they are** (nothing cancelled, nothing offset).

### 5.3 Exits/close events present

Trades 1,2,11,21,24 are closed (settled or exited; resting/executed: 27). Exit reasons on 1 (HARD_STOP, −$1.25), 2 (THESIS_INVALIDATED, +$0.66), 11 (THESIS_INVALIDATED, +$8.96), 21 (THESIS_INVALIDATED, −$0.08), 24 (HARD_STOP, −$2.34). These were not placed by this session — they remain as-is.

---

## 6. What this audit is NOT

- This audit does **not** re-run gates or place orders — it is read-only.
- Duplicated positions are **reported**, not corrected (no cancellation/adjustments; #377's disposition rule assigns owner disposition of resting stacked legs).
- Event-direction guarding proposed by #377's pushed hunk is **not implemented here** (owned by that branch).
- No GitHub issue comment was posted, no claim was made (correctly — none of this is claimed scope).

---

## 7. Recommended changes (ordered; owner-tagged)

**Tier 0 — no code, pure process (any owner):**

1. **Ask owner #377 to land their pushed event-direction guard** (pipeline hunk + `position_guard_b682dfa8.py`) before anything else in this area. It is already written, verified, pushed, and unmerged. Do not duplicate its scope in a new module.
2. **Treat the exec-session audit as the source of truth for REJECT-off trades.** Report the 12 REJECT-off trades + the stacked signals to the #377 owner with this report as fresh evidence.
3. **Hold the exit-side guard on the integrated-cycle path** — both the pipeline and `cycle__sh9531e0ea` should refuse an order candidate when the same event already carries a same-direction exposure (see #377's helper). This is the single highest-leverage fix in this area.

**Tier 1 — coverage expansion (owner: #376 / #386; deferred here):**

4. **Extend `SPORTS_FULLGAME_SERIES` + `LEAGUE_PREFIXES` + resolution ingest** with evidenced series per sport (NHL `KXNHLGAME` + `KXNHL1P/2P/3P` + `KXNHLTOTAL` + `KXNHSPREAD`; Soccer `KXEPLGAME`-ish full-game series **only if verified**, Tennis `KXITFMATCH`, Cricket `KXT20MATCH`/`KXWT20MATCH`/`KXODIMATCH`), keeping the evidence standard: "wrong name returns 0 rows, never wrong rows". Wrong names are a no-op, never a wrong bet.
5. **Extend the `series_categories` map** with the verified new labels: `KXPGATOUR` → Golf; `KXPREMMATCH` → Rugby; `KXBOXING` → Boxing; `KXSERIECGAME` → Soccer; `KXSIXKINGSMATCH` → Tennis (title-verified, but note the "six kings" framing needs a deliberate decision rather than a default); verify Tennis/Cricket/Golf/Rugby/Boxing/MMA via titles in the demo DB before committing any prefix.
6. **Estimators:** add `MARGIN_SD` / `PYTH_EXPONENT` (VERIFY-flagged priors, not lookalike NBA values) and —
   (a) NHL: Poisson-ish/REF-independent draw/OT model (NHL shootouts), (b) soccer: 3-way (win/draw/loss) with away/home split, (c) tennis: best-of-sets win-probability model on set-score priors, (d) golf: field-softmax with leaders-differential, (e) MMA/boxing: rating-logistic on fight history, (f) cricket: two-innings totals/win-probability (bat/ball duel model), (g) rugby-league: margin Normal with draw-elimination. Existing `estimators.py` features `Estimator B` is basketball/football-shaped; it cannot model these at all — needs a new model family (`category_models.py` is the closest existing template for this, just for non-sports categories). Do **not** extend the NBA-only `MARGIN_SD` mechanism to these sports without new evidence.
7. **Market-slate + pipeline** — only after (4) and (5) land and the sports have team ratings. The market-slate path currently hardcodes sports in `CODE_FEED_SPORT`; any new league must have `SPORT_MAP` + ESPN feed segment + team-identity source (`market_slate._parse_event_teams`) before those codes are booked into slate fetches.
8. **No new leagues get `bet`able status from Tier 1 alone.** Coverage = market storage + analysis; only the sports with verified official-data provenance + games + team_stats get signals rerun. No promotion — this is a research scope, not an execution promotion.

**Tier 2 — structural improvements (any informed owner):**

9. **Stop the 20-page cap from hiding sports.** The global listing hits its 20-page limit every cycle (limitation log 207–221). The current sports universe silently excludes the leagues that would matter most to us (NHL stored 3,465 rows — invisible to global listing). Per-series fetches (already implemented for games) should be the default for `SPORTS_FULLGAME_SERIES` of each new sports universe, not only the NBA/NFL set.
10. **Harden trade-cycle idempotency beyond `client_order_id`.** Cycle dedup is per-ticker/per-coid, which is how trade 19 duplicates trade 12 (same signal, same side, two "fresh" coids), and how trades 29/30 + 31/32 stack near-perfect same-direction pairs. The event-direction guard from #377 should cover all three placement paths (market_slate, pipeline, cycle). Additionally, consider reusing `signals.id` for idempotency — the trade should not be writable when the signal is REJECT and the cycle path uses a **different gate configuration** than the pipeline path. Those two are supposed to agree; today they don't.
11. **Reclassify the Esports esports series with a mask, not a mislabel.** `KXESOCCERGAME` is in the `Esports` label because it is. It's soccer-by-name but not soccer-by-rules — a kind-of-soccer. Leaving it under `Esports` is the honest label; do **not** reclassify it as soccer to "widen coverage" — that would violate the same evidence standard.
12. **MMA is not covered.** Recommend: wait. No series, no titles, no verified official-data source. Do not invent. Revisit once the demo listing or official Kalshi series list shows MMA series present.

---

## 8. Verification in this session

- [x] Repo read-only audit (markets/signals/trades/limitations/resolutions) — all from committed DB, DB md5 before/after unchanged
- [x]  focused tests (league coverage/sim coverage): 23/23 green under local pytest venv
- [x] `py_compile` on the files in scope: clean
- [x] Secret scan (§2)
- [x] Fresh current-state trades↔positions audit (§5), including the trades placed after #377's last audit (ids 18–23, 27–32)
- [ ] Full suite / CI gate — not run here (not the research scope); CI is the merge gate
- [ ] Exchange-side position correlation — not run (needs secrets / an exchange call; #377's `--exchange-check` is the sanctioned path)

---

## 9. How to reproduce

```bash
# Read-only audit (no writes)
python3 - <<'PY'
import sqlite3, urllib.parse
db = "data/savehumanity.db"
conn = sqlite3.connect("file:" + urllib.parse.quote(db) + "?mode=ro", uri=True)
for table in "markets signals trades limitations_log market_resolutions".split():
    print(table, conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0])
PY
# focused tests
.venv/bin/pytest tests/test_league_coverage__sh8ad98666.py tests/test_sim_coverage__shc90b98dd.py -q
```

---

## 10. Bottom line

- The API key/key pair is **secure** (env/Actions-secrets, no tracked PEM, zero real key bodies).
- The current system covers NBA/NFL/NCAA. NHL and soccer are present as **stored markets, with zero pipeline wiring**; tennis and cricket have the same shape; golf/rugby/boxing are present but unmapped; **MMA is absent** — all expected, all evidenced.
- The trades placed by the unseen agent (integrated cycle) are **not clean**: 12 of 32 trades hang off REJECT signals; three events carry stacked same-direction exposure (MIADAL, ORLIND, CHIATL), one event carries duplicate trades on one signal (LACIND 40+9+9, MIADAL 10+5+5), and the MINDEN complementary pair shows the same event placed from both paths. **No trade was cancelled, offset, or hedged by this session**; this report leaves every position exactly as-is.
- The fastest, highest-confidence move is to **land #377's pushed event-direction guard**, then defer the expansions to the #376/#386 owner with #4/#5/#6 above as the checklist.
