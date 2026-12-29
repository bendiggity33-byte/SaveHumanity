# Session log — arena/f10f1aa9-savehumanity (non-sports category strategy & settlement research)

**Branch:** `arena/f10f1aa9-savehumanity` (base `013891099f5f35b22238417342eac4e5cc3d3cc1` of `main`)
**Claim:** [Issue #316](https://github.com/bendiggity33-byte/SaveHumanity/issues/316)
**Date:** 2026-12-29 UTC
**Status:** needs-review on PR

## Scope (read-only, no orders, no DB writes, no secrets, no network)

Isolated, additive research pack over the committed DB and the category-probe payload
(`data/category_probe/category_probe__sh41d75d7f.json`).  No frozen strategy, gate threshold,
sizing rule, settlement rule, canonical file, or shared report was changed.  No order was
placed or journaled.  No new workflow or schedule was added.

## Files

- `savehumanity/category_strategy__shf10f1aa9.py` — isolated, stdlib-only analysis engine (offline).
- `data/category_strategy__shf10f1aa9__payload.json` — machine-readable payload.
- `reports/CATEGORY_STRATEGY__shf10f1aa9.md` — human report (9 sections).
- `tests/test_category_strategy__shf10f1aa9.py` — 14 offline tests (fixture-built DB, no network).
- `file_registry.json` — regenerated (new entries + one honest staleness fix, see below).

## What the pack does

1. **Price-path integrity by category** (DB `price_ticks` × `markets`): markets, ticks, live-book
   ticks, live-mid ticks, ticks/market, live-book share — for the full universe and the non-sports
   categories named in the brief (Weather, Culture, Crypto, Economics, Commodities, Finance,
   Politics, Mentions, Perps/Futures, Tech/Science, Other, Esports, Soccer, Tennis, Cricket,
   Baseball, Intl Basketball/Hockey).
2. **Final-mid vs settled outcome calibration** over the 600 `market_resolutions` (all Kalshi DEMO,
   2026-12-28): Brier, majority-side accuracy with Wilson 95% CI, fee-free and fee-adjusted
   (Kalshi taker formula `round_up(0.07·C·P·(1−P))`) per-$1 majority-side ROI, and the settlement
   mix (YES/NO) per category.  **Honest headline:** 598 of 600 resolved markets carry no live
   final mid (dead books, `yes_mid=null`, `last_price=0.0`) — calibration on them is impossible
   from stored data.  Only 2 resolved markets have a live final mid and both are demo-test
   `KXQUICKSETTLE` markets ("1+1 = 2/3"), so calibration is reported as evidentiary, not actionable.
3. **Time-to-close × liquidity bands** (DB ticks, latest non-synthetic tick per market):
   <1h / 1h–24h / 24h–72h / 72h–7d / >7d — live-tick presence by band.
4. **Weather deep dive:** KXHIGH/KXLOW/KXRAIN/KXSNOW family concentration from the probe
   (279 weather series; KXHIGH 35 series/119 books in 25 series; KXRAIN 57 series/80 books in
   2 series; KXLOW 35 series/9 books in 4 series; KXSNOW 6 series/0 books), DB weather-category
   tick counts, and honest gap reporting: weather events/revisions/actuals are 100%
   SEED_SYNTHETIC (6 events / 18 revisions / 0 actuals) — the question "does an NWS forecast
   revision move the KXHIGH mid?" is NOT answerable from stored data.
5. **Category ranking by fillable books** from the probe payload (two-sided markets, two-sided %,
   median close time, geo-block status, universe label) with test/synthetic rows skipped.
6. **Watchlist** of non-sports categories with two-sided books (non-blocked first), including
   which close within 72h.
7. **Settlement outcome mix** by category (full 600-market view) — the full, unskippable view
   (see §3a of the report).
8. **Spread distribution** of live-book ticks per category (median/thin share) — NBA/NCAA/Weather
   ticks are thin (0.01–0.04); Finance/Mentions/Politics live books are wide (0.87–0.98).
9. **Near-term fillable opportunities** (live book + closing <72h): 208 non-sports markets across
   8 categories — Weather 35 (KXRAINSHARD2), Finance 99 (KXINXU, wide spread), Commodities 9,
   Other 42 (demo-test), Mentions 4, Perps/Futures 2, Intl Basketball 11, Soccer 6, Esports 4,
   NCAA Football 10, NCAA Men's Basketball 3, Commodities 9.  (Sports NBA/NFL excluded from
   the non-sports headline; see §5.)

## Key findings (honest)

- 600 resolved markets (2026-12-28): 239 YES (39.8%) / 361 NO (95% CI [36.0%, 43.8%]).
- Settlement mix by category: Other 454 rows 212 YES (46.7%); Esports 66 rows 24 YES (36.4%);
  Crypto 46 rows 0 YES (0.0%, demo-test series); NFL 16 rows 0 YES (0.0%, demo-test series);
  NBA 12 rows 2 YES (16.7%); NHL 3 rows 0 YES; Perps/Futures 3 rows 1 YES (33.3%).
- Price-path integrity: NBA 27.1% live-book, NFL 44.8%, Esports 5.8%, Crypto 0.2%, Weather 12.7%,
  Culture 0.0% (dead), Finance 100% (only 693 ticks, 1 batch), Politics 12.8%, Mentions 51.2%,
  Other 48.6% (mostly KXQUICKSETTLE demo-test), Economics 0.8%, Commodities 2.6%.
- Live final-mid snapshot by category (latest non-synthetic live-mid tick per market):
  Finance 99 markets (KXINXU 84), NBA 1073 (KXNBASPREAD 330), NFL 468 (KXNFLSPREAD 229),
  Esports 83 (KXEBASKETBALLGAME 53), Weather 36 (KXRAINSHARD2 35), Mentions 6 (KXTRUTHSOCIALD 4),
  Politics 6 (KXAPRPOTUS 2, KXTRUMPNOMNUM 2), Crypto 1, Economics 1…
- Time-to-close × liquidity (DB, all markets): <1h — 47 of 66 markets have a live tick (71.2%);
  1h–24h — 11 of 1709 (0.6%); 24h–72h — 157 of 3942 (4.0%); 72h–7d — 7 of 690 (1.0%); >7d — 97 of 7058 (1.4%).
- The probe payload (2026-12-28T00:57:12Z) is a snapshot; numbers are stale and cannot be used for live decisions.

## Defects found and fixed / noted

- `pipeline_summary.json` was registered in `file_registry.json` as 0 bytes (empty hash) although
  the committed file is 2324 bytes — regeneration fixes this staleness.
- `file_registry.json` regenerated (`savehumanity.ids.write_registry`); 2396 tracked files,
  0 collisions, 0 unregistered code drift.  This is a registry-only change; no data semantics changed.
- **Data gap (not fixed here):** `market_resolutions`/`markets` for settled markets store dead books
  (bid 0, ask 0, mid null, last_price 0.0, gridline 0.000-1.000 step 0.010).  598/600 resolved markets
  have no usable live final mid.  Fixing the ingest to retain pre-close mids is a canonical-code task
  (out of this session's scope).  Reported, not papered over.
- **Repo conventions:** no tile in the session opened a PR for itself; the PR is opened from this branch.

## Verification

- Focused tests: 16/16 pass (`tests/test_category_strategy__shf10f1aa9.py`) — 14 original +
  2 new (spread distribution, near-term fillable opportunities).
- Full suite green before and after: 1526 passed, 1 skipped, 4 xfailed, 5 xpassed (baseline
  established this session at 02:39 UTC).
- Payload regenerated deterministically from the committed DB + probe; the report is regenerated from the payload.

## Out of scope (explicitly not done)

- No order placed or journaled; no eligibility canary; no demo trade.
- No canonical shared files modified (no strategies/, validation.py, gates.py, estimator/simulation code,
  pipeline, dashboards, workflows, report-wide generators).
- No frozen threshold changed; no settlement rule changed; no new strategy adopted.
- No new workflow added (would be an Actions surface change; that belongs to integration).
- NWS / ESPN / live API data collection from this sandbox is egress-blocked (TLS EOF), so no external
  data was fetched; all analysis is offline on committed data.

## Follow-ups for integration owner / next session

1. Ingest fix (canonical): retain pre-close book mids for settled markets so settlement
   calibration is possible at scale.  Tracked here, not fixed.
2. Eligibility canary (D1 in [#206](https://github.com/bendiggity33-byte/SaveHumanity/issues/206)):
   owner approval needed; no canary placed.
3. Weather actuals (real NWS data) needed before any weather strategy test.
4. Re-run this pack when the DB is refreshed (next daily collect cycle).
