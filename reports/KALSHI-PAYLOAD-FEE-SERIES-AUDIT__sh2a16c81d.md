# Kalshi DEMO payload / fee / series audit — Issue #23 re-verification

**Session:** arena/2a16c81d-savehumanity · **Claim:** #81 · **Date:** 2026-12-25 (UTC)
**Scope:** branch-local audit only. No files owned by sessions #63 (PR #77) or #68
were edited; every required code change is logged as a handoff in §8.
**Tests:** `tests/test_kalshi_payload_audit__sh2a16c81d.py` (21 passed, 2 xfailed = the two
pinned defects H1/H5). Full suite after this session: **414 passed, 2 xfailed, 3 xpassed**.

> **Kalshi DEMO only.** Nothing in this audit placed an order. Live evidence below comes
> from committed Actions artifacts plus read-only public GETs against the demo catalogue.

## Verdict summary

| Question (Issue #23) | Verdict |
|---|---|
| Order payload correct vs current official API? | ✅ **Yes** — canonical `savehumanity/kalshi_client.py` already uses CreateOrder **V2** (`POST /portfolio/events/orders`, bid/ask book side, YES-terms dollar-string price, fixed-point string count, required `time_in_force` + `self_trade_prevention_type`, deterministic `client_order_id`). Legacy `/portfolio/orders` now returns `410 Gone` (`deprecated_v1_order_endpoint`) per official docs. |
| Signature path rule correct? | ✅ Signs `timestamp_ms + METHOD + full path incl. /trade-api/v2`, query string excluded — matches docs and the working auth artifact. |
| Live demo auth works? | ✅ Committed artifact `data/auth_checks/latest_auth_check.json`: `2026-12-25T21:32:34Z, secrets_present=true, authenticated=true, exchange_status_ok=true`. Second source `data/h5e0c1b8a742__auth_checks.json` shows a non-simulated authenticated check (balance/positions keys returned). |
| End-to-end order path proven live? | ✅ Committed canary `data/h3f7c1d9b248__execution_canary.json` (`2026-12-25T22:16:17Z`): 1 contract on `KXNBAGAME-26DEC29MILOKC-OKC` @ $0.72 placed via `/portfolio/events/orders`, `order_id 01a2af46-…`, then cancelled (`reduced_by 1.00`). Infrastructure proof only — never counted as a strategy trade. |
| Fee formula correct? | ✅ Taker `0.07·C·P·(1−P)` verified against the official fee schedule (effective 2026-07-07). Code applies it unrounded and multiplier-free — conservative everywhere it matters, with two refinements in §3/H3. |
| Series tickers in config all live? | ❌ **No** — 6 of 23 configured tickers return no series on demo, 3 are annual-futures series misread as game series, weather is city-suffixed, and `KXLOW` collides with Lowe's KPI. Full table §5, replacements in H4/H5. |

## 1. Payload field-by-field (code vs official docs vs live canary)

Official spec: <https://docs.kalshi.com/api-reference/orders/create-order-v2>

| Field | Official V2 spec | Canonical client (`savehumanity/kalshi_client.py:199-226`) | Match |
|---|---|---|---|
| Endpoint | `POST /portfolio/events/orders` (legacy removed, 410) | V2 path, `place_order` | ✅ |
| `side` | `bid` = buy YES / sell NO; `ask` = sell YES / buy NO (everything quoted from YES leg) | `_V2_SIDE` mapping identical; pinned by `tests/test_canonical__sh98297a21.py` | ✅ |
| `count` | string, e.g. `"10.00"` | `f"{int(count)}.00"` | ✅ |
| `price` | string dollars, **YES price for both sides**, 4dp on cent grids (e.g. `"0.5600"`) | `f"{yes_price_cents/100:.4f}"`; NO-side callers convert to YES terms (`exits.apply_exit`, tested) | ✅ (subpenny caveat H6) |
| `time_in_force` | required: `good_till_canceled \| fill_or_kill \| immediate_or_cancel` (`GTT` invalid) | `good_till_canceled` default, `…_cancelled` normalized | ✅ |
| `self_trade_prevention_type` | required: `taker_at_cross \| maker` | `taker_at_cross` | ✅ |
| `client_order_id` | optional, ≤64 chars, `[A-Za-z0-9_\\-:+=/]`, unique per subaccount while open | `sh-` + 24 hex = 27 chars, deterministic per (strategy, signal) — spec-compliant; pinned §tests | ✅ |
| Response | flat `{order_id, fill_count, remaining_count, ts_ms[, average_fill_price, average_fee_paid]}`; 201 = accepted, check `remaining_count` | flat → normalized `{"order": …}`; pinned in this session's tests | ✅ |
| Idempotency | same `client_order_id` returns original order | mock + ledger fingerprint enforce; POSTs never auto-retried (GETs retry 429/5xx) | ✅ |
| Demo-only guard | — (project policy) | non-demo hosts refused at init **and** at order time; `ALLOW_REAL_MONEY=False` | ⚠️ substring check — H1 |

## 2. Live evidence already in the repo (no new credentials needed)

- **Auth:** `data/auth_checks/latest_auth_check.json` — 2026-12-25T21:32:34Z authenticated.
- **Canary:** `data/h3f7c1d9b248__execution_canary.json` — 2026-12-25T22:16:17Z, 1-lot V2
  order placed and cancelled on demo (script: `scripts/h196ef31f000__execution_canary.py`).
- **Workflows:** `kalshi-demo-auth-check.yml` (read-only, daily 06:00 UTC, secrets-gated,
  sanitized result committed back) and the canonical live cycle
  `hb0fdf6eb0eb30b7d__savehumanity_live_cycle__sh3210d634.yml`.
- **Sandbox limitation:** this sandbox's egress allowlist blocks `*.kalshi.co` from bash
  and holds no demo secrets, so no *new signed* call was made from here. All live checks
  above ran in GitHub Actions; the series/price checks in §5–§6 are unauthenticated
  public GETs against the demo catalogue retrieved 2026-12-25.

## 3. Fees — verified, with two refinements

Official schedule (effective 2026-07-07, <https://kalshi.com/docs/kalshi-fee-schedule.pdf>):

- **Taker:** `fee = round_up(M × 0.07 × C × P × (1−P))`, rounded up so fee + position cost
  lands on a centicent ($0.0001).
- **Maker:** `0.0175` coefficient **only** on series whose API `fee_type` is
  `quadratic_with_maker_fees` (maker multiplier default 0 elsewhere).
- Per-100-contracts: 10¢ $0.63 · 20¢ $1.12 · 50¢ $1.75 · 80¢ $1.12 · 90¢ $0.63 — pinned
  exactly by this session's tests against `staking.ev_per_contract`.

Refinements vs current code (`fee_rate=0.07`, taker, unrounded, M=1 everywhere):

1. **Per-series multiplier exists and is not always 1.** Live demo catalogue (2026-12-25):
   every verified series below is `fee_multiplier=1` **except `KXINX` = 0.5** (S&P 500 range).
   Code overstates KXINX fees 2× — conservative (rejects some +EV), never dangerous. → H3.
2. **Maker fees are venue-specific.** On **demo**, `KXNBAGAME` returns
   `fee_type=quadratic` (makers pay nothing); on **production** the same series returns
   `quadratic_with_maker_fees`. Secondary sources describing NBA maker fees describe
   production. Since this system is hard-locked to demo, the code's taker-only assumption
   is the right (conservative) model for resting orders on demo. Verify `fee_type` on the
   venue actually traded before ever changing venue. → H7.
3. Centicent rounding (< $0.0001/order) is immaterial vs the 3¢/contract EV gate; noted, not modelled.

## 4. Live price × time snapshot (demo, audit snapshot ≈ 2026-12-25T23:40Z)

Public GET `/markets?series_ticker=…&status=open`, retrieved 2026-12-25. Seconds-to-close
computed from the stated snapshot to game occurrence (sports) / `close_time` (weather).
Demo books are **thin** (open interest 0–26 contracts) — the config liquidity gate
(`min_market_open_interest=50`, spread ≤ 6¢) would correctly refuse every row below.

| Market | YES bid $ | YES ask $ | Last $ | Open interest | Secs to occurrence/close |
|---|---:|---:|---:|---:|---:|
| `KXNBAGAME-26DEC29MILOKC-OKC` (MIL @ OKC, occ. 2026-12-30T04:00Z) | 0.70 | 0.77 | 0.75 | 12.00 | 361,200 |
| `KXNBAGAME-26DEC29MILOKC-MIL` | 0.26 | 0.34 | 0.00 | 0.00 | 361,200 |
| `KXNBAGAME-26DEC29HOULAL-LAL` (HOU @ LAL, occ. 2026-12-30T06:30Z) | 0.45 | 0.55 | 0.00 | 0.00 | 370,200 |
| `KXNBAGAME-26DEC29HOULAL-HOU` (bid/ask derived: 1 − NO quote) | 0.50* | 0.55* | 0.00 | 0.00 | 370,200 |
| `KXHIGHNY-26DEC26-T51` (>51°F, close 2026-12-27T04:59Z) | 0.00 | 0.19 | 0.01 | 17.00 | 105,540 |
| `KXHIGHNY-26DEC26-T44` (<44°F) | 0.10 | 1.00† | 0.14 | 23.00 | 105,540 |

\* derived from the returned `no_bid_dollars/no_ask_dollars`. † one-sided demo book.
Weather `price_level_structure=tapered_deci_cent`: $0.001 steps outside $0.10–$0.90 —
see H6. Weather settlement source is **The Weather Company** (station CLINYC), not NWS:
NWS forecasts predict this contract, but forecast-vs-station basis risk is real (§7).

## 5. Series audit — config vs live demo catalogue (2026-12-25)

Method: unauthenticated `GET https://external-api.demo.kalshi.co/trade-api/v2/series/{ticker}`
per ticker. “No series” = endpoint returned no series object. Catalogues change seasonally —
re-run before pruning anything election-related.

| Config ticker | Demo verdict | Live title / fee | Action |
|---|---|---|---|
| `KXNRA` | ✗ no series | — | **Prune** (dead). Seed tickers using it are fictional anyway. |
| `KXNBAGAME` | ✅ | NBA Game · `quadratic` ×1 | Keep — the per-game NBA series. |
| `KXNBA` | ✅ | Pro Basketball **Champion** (annual future) · ×1 | Keep for futures categorization only; never fetch games here. |
| `KXNFL` | ✗ no series | — | **Replace with `KXNFLGAME`** ✅ NFL Game · ×1 |
| `KXNCAAF` | ✅ | NCAAF **Championship** (annual) · ×1 | Keep for futures; per-game is `KXNCAAFGAME` ✅ College Football Game |
| `KXNCAAM` | ✗ no series | — | **Replace with `KXNCAAMBGAME`** ✅ Men's College Basketball Game |
| `KXNCAAWB` | ✅ | Women's March Madness **Champion** (annual) · ×1 | Keep for futures; per-game is `KXNCAAWBGAME` ✅ Women's Game |
| `KXBTC` | ✅ | Bitcoin range (hourly, CF Benchmarks RTI) · ×1 | Keep |
| `KXETH` | ✅ | Ethereum range (hourly) · ×1 | Keep |
| `KXHIGH` | ✗ bare | city-suffixed: `KXHIGHNY` ✅ Highest temp NYC (Climate and Weather) | Prefix-categorize only; fetch full city tickers. |
| `KXLOW` | ⚠️ exists, wrong meaning | **Lowe's KPI (Companies)** · ×1 | **Collision** → H5. Weather low is `KXLOWNY` ✅. |
| `KXPRECIP` | ✗ bare | city-suffixed (exact tickers unverified on demo) | Discover via catalogue before fetching. → §9 |
| `KXWIND` | ✗ bare | city-suffixed (unverified) | Same. |
| `KXMENTION` | ✅ | What Will Someone Say? · ×1 | Keep |
| `KXPRES` | ✗ no series returned | — (off-cycle 2026-12?) | **Unverified, do not prune blindly** — recheck in season. |
| `KXPRIM` | ✗ no series returned | — | Same. |
| `KXGOLD` | ✅ | Price of gold (daily, Financials) · ×1 | Keep (config label “Commodities” is cosmetic). |
| `KXOIL` | ✅ | Price of oil monthly (Economics) · ×1 | Keep (label cosmetic). |
| `KXFED` | ✅ | Fed funds rate · ×1 | Keep |
| `KXCPI` | ✅ | CPI (BLS) · ×1 | Keep |
| `KXCOMPANY` | ✗ no series | companies are per-company series (e.g. `KXLOW`) | **Prune** bare ticker. |
| `KXSPX` | ✗ no series | — | **Replace with `KXINX`** ✅ S&P 500 range · **×0.5** |
| `KXINX` | ✅ | S&P 500 range · `quadratic` ×**0.5** | Keep + fee multiplier (H3). |

Not probed (out of config): perps (`KXSPXPERP` appears in legacy trees) trade on a separate
perps namespace — unverified here, flagged in §9. `KXNCAAMBGAME` settlement sources are
NCAA + ESPN; `KXNBAGAME`/`KXNFLGAME` settle on the governing league (+ESPN/NBA).

**Practical impact today is small:** canonical ingest pages *all* open demo markets
(`fetch_open_markets`, no per-series filter) and categorization is prefix-based, so the
verified game/weather tickers above categorize correctly despite the config gaps (pinned
in tests). The dead tickers bite only where code fetches *by* series (legacy collectors /
canary `SERIES` lists already use the correct `…GAME` forms).

## 6. Fresh seed cycle on this branch (2026-12-25T23:29:41Z)

`python -m savehumanity.pipeline --mode seed` (temp DB): **8 signals, 0 bets, 0 settled** —
all REJECT, because the PROVENANCE hard gate fails by design on SYNTHETIC seed data.
Signal-quality ranking (EV at decision): prop `…P026` +$0.247 (0.25u would-be),
prop `…P002` +$0.104, NBA `HAR-LAK` +$0.051, NCAA `GLK-PAC` +$0.004, then −$0.024 / −$0.075 /
−$0.331 / −$0.526. Realized-PnL rankings are empty (no settled seed trades) — the canonical
`reports/RANKINGS.md`, `OPEN_QUESTIONS.md` etc. regenerate from the live DB in Actions.
Generated-file churn from this run was reverted (shared outputs belong to the integration
agent); numbers above are the run's evidence. Note: each pipeline run also *rotates*
`reports/snapshots/` (deletes prior snapshot files) → H8.

## 7. Injuries → in-game win-probability path: what exists, what's missing

**Exists (pre-game):** Estimator B redistributes lost minutes to healthy teammates at 85%
replacement efficiency (`estimators.adjusted_player_minutes`); the simulator also runs a
healthy counterfactual and reports `injury_swing_home_win` (win-prob with vs without the
current report). Injury PDFs are stored verbatim with revision + retrieval timestamps and diffed.

**Missing:** any *in-game* conditional path — P(win | score differential, clock remaining,
star player removed at minute *t*). The user's hypothesis (injuries swing in-game win
probability through rotations/paces) is not yet testable in code. Proposed design for the
estimators owner (research only, no code changed here):

1. Quarter-state Monte Carlo: condition on (score diff, time remaining) from play-by-play;
   simulate remaining possessions with Estimator-B player rates.
2. Injury shock: at a drawn minute (hazard from historical injury timings), remove the star,
   redistribute minutes at the same 85% rule, optionally widen pace SD.
3. Output: distribution of Δwin-prob vs no-injury path — the tradable quantity vs live price.
4. Backtest protocol: replay settled games' play-by-play, compare predicted Δ vs observed
   price moves in the 15-min collector ticks; pre-register thresholds before trusting it.

## 8. Handoffs (owners named; nothing below was edited by this session)

| # | Finding | Owner / vehicle | Evidence |
|---|---|---|---|
| H1 | Demo-host guard is a substring test (`"demo" in base_url`): lookalike hosts pass | #63 / PR #77 (`kalshi_client.py`) | This session's xfail `test_lookalike_non_demo_host_refused`; #63 finding #2 |
| H2 | `import savehumanity.gates` **fails at base** (`RiskConfig` not in `config.py`); `analysis.py` imports `fee_estimate` from it, so `savehumanity.analysis` is also unimportable. Suite stays green because the canonical pipeline uses `validation.py` and no test imports those modules. | #63 / PR #77 touches `gates.py` (+52) — confirm the fix lands | reproduced 2026-12-25; `grep` importers: `analysis.py`, `arena_d6aa/engine.py` |
| H3 | Fee model: add per-series multiplier (KXINX ×0.5) + centicent rounding; read `fee_type` per series from `/series/{ticker}` at ingest | staking/gates owner (#63 scope) | §3, §5 |
| H4 | Config series prune/replace: drop `KXNRA`, `KXCOMPANY`; `KXNFL→KXNFLGAME`, `KXNCAAM→KXNCAAMBGAME`, add `KXNCAAFGAME`, `KXNCAAWBGAME`, `KXSPX→KXINX`; keep futures series labelled as futures | config/integration owner | §5 |
| H5 | `KXLOW` collision: Lowe's KPI tickers (`KXLOWE*`) categorize as Weather | config owner | xfail `test_lowes_kpi_not_miscategorized_as_weather` |
| H6 | Subpenny weather tails (`tapered_deci_cent`, $0.001 steps) cannot be expressed by the cents-integer `place_order` API; read `price_level_structure` per market | kalshi_client owner (#68/#63) | §4 weather rows |
| H7 | Demo vs prod `fee_type` divergence (NBA: demo `quadratic`, prod `quadratic_with_maker_fees`) — never import prod fee assumptions into demo EV | integration (documented here) | §3 |
| H8 | Pipeline snapshot rotation deletes previous `reports/snapshots/*` each run (observed, reverted this session) | reports owner | §6 |

## 9. Limitations of this audit (manual review)

- Sandbox egress allows only GitHub/npm/PyPI from bash and holds no demo secrets: no new
  signed/authenticated call was made from here. Auth + canary proof is from committed
  Actions artifacts (§2); series/price proof is public GETs (2026-12-25).
- Series catalogues are seasonal: `KXPRES`/`KXPRIM` returning nothing in late December may
  mean off-cycle, not nonexistent. Weather precip/wind city tickers and perps tickers were
  **not** verified — discover via `GET /series` in-season before collecting.
- Demo prices/depth (§4) are demo-venue values, not production odds; thin books expected.
- Fee schedule referenced is the 2026-07-07 official PDF; Kalshi can reschedule (check
  <https://kalshi.com/fee-schedule> before live reliance).

## Sources

- Create Order (V2) official docs — https://docs.kalshi.com/api-reference/orders/create-order-v2
- Kalshi fee schedule (effective 2026-07-07) — https://kalshi.com/docs/kalshi-fee-schedule.pdf
- Demo series/market GETs — https://external-api.demo.kalshi.co/trade-api/v2/series/{ticker} ·
  https://external-api.demo.kalshi.co/trade-api/v2/markets?series_ticker=… (retrieved 2026-12-25)
- Repo evidence — `data/auth_checks/latest_auth_check.json`, `data/h3f7c1d9b248__execution_canary.json`,
  `data/h5e0c1b8a742__auth_checks.json`, workflows `kalshi-demo-auth-check.yml` /
  `hb0fdf6eb0eb30b7d__savehumanity_live_cycle__sh3210d634.yml`
- Issues — #23 (parent), #81 (this session's claim), #63/PR #77 (host-guard + gates owner)
