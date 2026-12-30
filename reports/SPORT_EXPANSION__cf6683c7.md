# Sport expansion — coverage audit + trades↔positions correlation (arena/cf6683c7, 2026-12-30)

**Scope:** NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby.
**Guarantees:** Kalshi DEMO only · read-only audit (all DB access `mode=ro`, SELECT-only) ·
**zero orders placed, cancelled, offset or hedged** · report-only findings — no finding in this
document can trigger an exchange action · offline (egress limited to GitHub/npm/PyPI), so
exchange-side order/fill/position state is **not verifiable here** and is assigned to the owner.

Canonical DB at audit time: `data/savehumanity.db` sha256 `82bd6e7099ef21e066d29b6de9823f66f6869a71b9b0afe1944b433c16818275` (bot cycles rewrite it every ~15 min; counts may drift upward, verdicts will not).
Reproduce: `python -m savehumanity.sports_coverage__cf6683c7 --db data/savehumanity.db --ledger data/LEDGER.jsonl [--json] [--fail-on-findings]`

---

## 1. Coverage measured (tracked demo DB, 2026-12-30)

Markets are counted by each sport's series family (evidence registry); rows stored under `category='Other'` are included this way because stored rows self-heal only on the next live re-ingest. `stored as Other` = how many of those markets still carry the pre-fix category.

| Sport | Markets | (→ stored as Other) | Series | Resolutions | Games | Signals | Trades | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| NHL | 3,578 | 0 | 20 | 35 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Soccer | 2,490 | 122 | 139 | 0 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Tennis | 220 | 2 | 7 | 0 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Cricket | 72 | 2 | 4 | 0 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Rugby | 4 | 4 | 1 | 0 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Boxing | 8 | 8 | 1 | 0 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Golf | 1 | 1 | 1 | 0 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| **MMA** | **0** | — | **0** | 0 | 0 | 0 | 0 | **NO_MARKETS — no ticker may be invented** |

Totals: **6,373 markets across 7/8 sports; 35 stored resolutions (all NHL player-prop / period series); 0 verified games, 0 signals, 0 trades for all eight sports.** Every sport is `MARKETS_ONLY_NO_MODEL_INPUTS`; **none is order-enabled**, and this change does not enable any.

### Why "markets only" is the honest ceiling

The ingest pipeline (`market_slate.GAME_SERIES_LEAGUE`, `team_abbreviations`, `team_stats`, `games`) only carries **NBA/NFL/NCAA** — e.g. `team_abbreviations` = 30 NBA clubs; `games` = 56 NBA / 19 NCAAM / 12 NCAAW / 5 NCAAF / 2 NFL; simulations reference NBA-style estimator inputs. There is no soccer/NHL/tennis/… schedule, club-code map, ratings or prop history anywhere in the canonical DB. Expanding *bet* coverage therefore needs new feeds + models + a settlement sweep — not a config line. See §5.

## 2. Categorization wave 6 (this change) — 38 series-prefix entries, 874 stored rows reclassified with title evidence

Before this change these series sat in `Other` (5,220 rows) and were invisible to category reports/gates. Every mapping below was verified against stored titles (mode=ro):

- **Soccer (+107 newly mapped; +122 visible incl. 15 `KXISRNLGAME` rows still stored as `Other` at audit time; 2,490 total):** `KXSERIEC` (Italian Serie C; "Tie is the result", Ospitaletto/Lumezzane/Crotone), `KXCOPPAITALIA` (Monza/Milan; Reg Time), `KXCOPADOBRASIL` (Bare EC RR/Agro; Reg Time), `KXTACAPORT` (Farense/Academica de Coimbra/Vicente Barcelos; Reg Time), `KXINDSL` (Indian Super League: Odisha/East Bengal/Kerala; ties), `KXHKPL` (Hong Kong Premier League), `KXMYSL` (Malaysia Super League: Penang FA/Kuching City/Brunei DPMM; goals totals, BTTS).
- **Golf (+1):** `KXPGATOUR` ("Masters Tournament: Brooks Koepka wins").
- **Boxing (+8):** `KXBOXING` ("Jean Carlos Vargas wins", "Kazuto Ioka wins", "Daiya Kira wins", "Reymart Gaballo wins").
- **Rugby (+4):** `KXPREMMATCH` (English Premiership union: Northampton Saints / Harlequin FC / Gloucester / Bristol Bears).
- **Tennis (+2):** `KXSIXKINGSMATCH` (Six Kings Slam — Zverev/Djokovic).
- **Cricket (+2):** `KXWODIMATCH` (Indian women's domestic one-day: Uttarakhand Women v Chhattisgarh Women).
- **Intl Basketball (+318 newly mapped; 342 visible incl. 24 already-mapped `KXNBBGAME` rows):** `KXNBB` (Novo Basquete Brasil — EC Uniao Corinthians; "by over N points", 160+ point totals — points semantics, no ties), `KXBBSERIEA` (Italy LBA: Pallacanestro Varese/Olimpia Milano), `KXACB` (Spain: Valencia Basket/Obradoiro/Bilbao), `KXTBL` (Türkiye: OGM Ormanspor/MKE Ankaragucu Basketbol), `KXCNBL` (China NBL), `KXLPBC` (Colombia: Toros de Sincelejo/Leones de Barranquilla), `KXWNBL` (Australia WNBL), `KXWKBL` (Korea WKBL), `KXWCB` (China WCBA, women), `KXEASL` (East Asia Super League), `KXNKL` (Lithuania NKL), `KXKLS` (Serbia KLS: KK Tamis/KK Vojvodina), `KXSESBL` (Sweden: KFUM Umea/BC Lulea), `KXBIHD1` (Bosnia), `KXCZENBL` (Czech NBL: USK Prague/Slavia Prague), `KXINL` (Israel NBL: Elitzur Yavne BC), `KXNBIG` (Hungary NB I), `KXSLB` (Super League Basketball UK: Surrey 89ers/Newcastle Eagles), `KXLATESTGAME` (Baltics: BC Parnu/BC Kalev/Keila), `KXSKLGAME` (Slovenia: Zlatorog Lasko/KD Ilirija).
- **Intl Hockey:** `KXLIIGA` (Finnish SM-liiga: KooKoo Kouvola/Jokerit/TPS/HPK).
- **Baseball:** `KXABL` (Sydney Blue Sox / Brisbane Bandits — **Australian Baseball League**, not basketball; deliberately not mapped to Intl Basketball).
- **New categories:** `Lacrosse` (`KXNLL` — National Lacrosse League: Georgia Swarm/Colorado Mammoth/Vancouver Warriors/Rochester Knighthawks), `Darts` (`KXDARTS`), `Chess` (`KXTITLEDTUESDAY`, `KXTITLEDTUESTOP` — chess.com "Titled Tuesday").
- **Token fallbacks** added (whole-token equality, forward-looking): NHL, Soccer(EPL/MLS/LALIGA/BUNDESLIGA/SERIEA/SERIEB), Tennis(ATP/WTA), Golf(PGA/LPGA — `MASTERS` deliberately excluded), Cricket, Boxing, MMA(UFC/MMA/BELLATOR/PFL — no demo markets exist; categorizes nothing today), Rugby(NRL), Lacrosse(NLL), Darts, Chess.
- **Frozen pins intact:** `KXGOLDH*`→Commodities, `KXQUICKSETTLE`→Other, `KXSCOTTISHPREM*`→Soccer, `KXISRNLGAME`→Soccer, `KXABL`→Baseball (asserted in tests).

**Not mapped (no evidence, nothing invented):** any UFC/MMA/Bellator/PFL series (zero rows in the demo ingest), and the ~40 3–10-row `*_GAME` series with only team-name evidence that remain `Other` deliberately.

## 3. Trades ↔ positions correlation audit (the directive)

`savehumanity/sports_coverage__cf6683c7.py::correlation_audit` — mode=ro, SELECT-only, nothing cancelled/offset/hedged.

### 3.1 Tracked DB `trades` (32 orders, all NBA game markets)

| Measure | Count |
|---|---:|
| Total / open (`executed`+`resting`) | 32 / 27 |
| Linked to **BET** signals, ticker+side matching ("correlated position proxy") | 21 trades; 17 of those still open |
| Linked to **REJECT** signals (never order-eligible) | 12 total, **10 still open** (ids 18, 20, 22, 23, 27, 28, 29, 30, 31, 32 — all `SH-9531E0EA-integrated-cycle-v1`) |
| Side flipped vs linked signal | 7 total (ids 18, 20, 21, 23, 27, 30, 32); 6 still open |
| Orphans (no/missing signal) | 0 |
| `kalshi_order_id` missing (local-only placeholders) | 0 |
| Events with **opposing** exposure | **1** — `KXNBAGAME-26DEC29LACIND` |
| Events stacked same-outcome open orders | 2 — MIADAL (MIA +20: #12 exec/BET + #18/#19 rest/REJECT), CHIATL (ATL +8: #31/#32 rest/REJECT) |
| Same ticker+side duplicated open orders | 1 — ORLIND (#16 exec/BET + #22 exec/REJECT) |

**LACIND (the one hedge-shaped event):** trade **14** YES-LAC 40 @ $0.25 (1.0u, slate v2, BET signal 220) executed; trade **29** YES-IND 9 @ $0.26 (0.25u, legacy cycle, REJECT signal 321) resting; trade **30** NO-LAC 9 @ $0.26 (0.25u, legacy cycle, REJECT signal 320; linked signal side=yes → side flip) resting. Two-club no-tie event ⇒ outcome exposure **LAC +40 vs IND +18**. YES-IND and NO-LAC are the same IND-direction, so the legacy orders oppose trade 14. **This is a potential local open-order hedge — not proof of an exchange-filled hedge** (29/30 are resting; fills/positions not verifiable offline). Per the directive this audit creates **no** offset: the hedge (if any) is the owner's call, and #389 (REJECT-linked orders ↔ pause pending reconciliation) remains the controlling issue.

### 3.2 Legacy hash-ledger `data/LEDGER.jsonl` cross-check (17 MB, hash-chained)

`ledger_audit()` streams the ledger and cross-checks ORDER_ATTEMPT coids against `trades.client_order_id`. **The `trades` table is not the only place orders were logged:**

| `ORDER_ATTEMPT` status | Count |
|---|---:|
| DUPLICATE_PREVENTED | 404 |
| DRY_RUN | 173 |
| FAILED_LOGGED | 13 (400 invalid_price ×6 — legacy half-cent pricing; 403 geo "Trading_is_not_currently_available…" ×7, 2026-12-25T21:26Z) |
| **SENT** | **7 — all missing from `trades`** |

SENT (Kalshi DEMO, 2026-12-25, NBA player props; ledger says "status":"SENT", order path believed transmitted):

| ts (UTC) | ticker | side | count | price | client_order_id |
|---|---|---|---:|---:|---|
| 21:25:06 | KXNBAAST-26DEC25OKCMIN-OKCAMARA15-6 | ask | 20 | 0.50 | 4b39a3c6-6918-5bfd-9d8d-39f9ab404040 |
| 21:25:06 | KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15 | ask | 30 | 0.50 | 06d7e6c6-5f3a-550c-8be8-aa465104c6e5 |
| 21:25:10 | KXNBAPTS-26DEC25MIABOS-MIAAWIGGINS22-10 | ask | 28 | 0.65 | f8d1a759-084c-5802-af29-f5aca78e997f |
| 21:28:31 | KXNBAPTS-26DEC25MIABOS-BOSJTATUM0-35 | bid | 62 | 0.08 | a0982f30-ec61-5a84-85c3-0bc2c57c2b32 |
| 21:28:33 | KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-30 | ask | 30 | 0.50 | c798ff5f-6287-57e9-a161-2872b1275edc |
| 21:28:34 | KXNBAPTS-26DEC25OKCMIN-OKCNCLIFFORD10-5 | ask | 20 | 0.50 | 1d46869a-5e3e-5bc6-bd37-83f806f58547 |
| 21:28:34 | KXNBAPTS-26DEC25OKCMIN-MINTLYLES41-10 | ask | 75 | 0.80 | 95b609eb-10c1-5809-80a7-e84e9643038f |

These have **no correlated `trades` rows, no correlated signals in the DB, and no locally verifiable positions** (demo props markets; the geo-403 wave began 55 s after the first SENT, so fills are doubtful — but unverifiable from here). They predate the 2026-12-26 order-path hardening (#109/#111) that rejects non-integer cents: two of these (62 @ 0.08, 30 @ 0.50) are whole-cent-valid, so they may genuinely exist on the exchange. **Do not cancel/offset/hedge from this report** — disposition belongs to the owner after authenticated read-only reconciliation.

### 3.3 What "correlating position" can and cannot mean here

- **Locally verifiable:** every trade ↔ signal linkage, ticker/side match, event-direction collision, duplicate exposure, open/closed split (this audit).
- **Not locally verifiable (needs owner credentials, read-only):** exchange-side `GET /portfolio/orders`, `/portfolio/fills`, `/portfolio/positions` for (a) the 10 open REJECT-linked resting orders, (b) the 7 SENT props orders, (c) trade 14's LAC execution. Minimum bar before any new order flows: all three reconciled, LACIND disposition recorded on #389, legacy `SH-9531E0EA-integrated-cycle-v1` order path retired or gated to BET-only + event-duplicate guard (it hard-codes `duplicate_open_order=False` and bypasses signal linkage).
- **Zero actions taken by this session.** No cancel, no offset, no hedge, no order. The geo-403 log lines are new evidence for issue #110's restriction class.

## 4. Recommended changes (ordered)

1. **Owner reconciliation (highest priority, blocks re-enable):** run `scripts/reconcile_demo_orders__sh6e70c39b.py` (or equivalent) with read-only demo credentials; produce a per-coid disposition table (resting/filled/void/error) for the 7 SENT props orders and the 10 open REJECT-linked orders; record on #389 and close/void per pre-registered rules. **No hedging of LACIND by creating new orders; any reduction of size is an owner decision, not an automated one.**
2. **Retire the legacy order path** (`SH-9531E0EA-integrated-cycle-v1`) or hard-gate it: BET-only linkage + same-event duplicate/exposure guard (the canonical `_emit_signal` path already gained one under #388/#390; the legacy cycle bypasses it).
3. **Re-ingest markets** so the §2 recategorization self-heals (`category` updates on upsert; no DB rewrite from this change). Verify with `python -m savehumanity.sports_coverage__cf6683c7 --db data/savehumanity.db` after the next live cycle (expect Golf/Boxing/Rugby/Cricket/Tennis to flip to stored-correct counts).
4. **Do not extend `GAME_SERIES_LEAGUE` to these sports yet.** Soccer/boxing/rugby/cricket games carry draw/tie/no-result semantics (121 stored titles contain "Tie is the result"); golf is N-way; tennis settlement turns on retirement rules; MMA doesn't exist on this exchange. Two-leg complementarity assumptions in the slate path would silently misprice all of them. NHL is the nearest candidate (moneylines are complementary; OT-deciding) but still has **zero** verified games/team_stats locally.
5. **Per-sport readiness gate before any order flows** (all must exist, in this order): (a) official schedule+results feed per sport with provenance hash, (b) `team_abbreviations`/`games` coverage for the sport's fixtures actually on the board, (c) market-slate or model inputs that pass PROVENANCE, (d) resolution sweep returning verified finals (currently **0/… for all 8 sports except 35 NHL prop rows**; the settlement planner must not sit empty), (e) ROI sample ≥30 resolved signals per strategy before sizing up.
6. **MMA:** no demo markets — do nothing until Kalshi lists one; then verify titles before categorizing (`UFC`/`MMA` tokens are already in place). **Boxing/rugby/golf/cricket/tennis:** treat every settlement rule as market-specific (draws, retirements, playoffs, DLS/no-result) — read the market rules page before any exposure math.
7. **Housekeeping:** `file_registry.json` updated surgically for this change's code-scope only (bot-artifact churn under `data/` deliberately untouched — the integration agent/bots own those entries).
8. **Follow-up reports:** after re-ingest, re-run category reports (`category_audit`, ROI leaderboard) and re-derive the 8-sport slice; file the reconciliation dispositions in `reports/LIMITATIONS.md` via the integration agent.

## 5. What was NOT done (and why)

- **No model/prior invention.** No `estimators.py` priors, `MARGIN_SD` rows or ESPN/NHL feed credentials were added — unverifiable constants would violate the repo's no-invention rule. Estimator priors exist only for leagues with ingested stats (NBA/NFL/NCAA family).
- **No DB writes.** `mode=ro` throughout; `games`, `trades`, `markets` untouched (the config fix takes effect on next ingest by upsert design).
- **No order governance edits.** `market_slate.py`, `pipeline.py`, `exits.py`, workflows — untouched (owned by other in-flight branches).
- **No hedging.** Explicitly out of scope; findings are reported for the owner.

## 6. Verification

- `python -m pytest tests/` → **1894 passed**, 1 skipped, 1 xfailed (62 tests in `tests/test_sport_expansion__cf6683c7.py`).
- `ruff check savehumanity/` → clean; `python -m compileall savehumanity/sports_coverage__cf6683c7.py` → clean.
- Both registry-currency tests pass after surgical regeneration (code-scope only).
- Audit CLI exits 0; `--fail-on-findings` exits 1 solely as a reporting gate (it cannot act).
- DB opened read-only for every audit call; mtime/hash stable across runs of this session's tooling (bot commits from *other* cycles move it independently — see audit-time hash note).
- Limitations: exchange-side positions/orders/fills unverifiable offline (owner action R1); demo-exchange geo restriction (#110) blocks GitHub-hosted sports orders; no API key is used or needed for anything in this change (keys stay in GitHub Actions secrets, untouched).
