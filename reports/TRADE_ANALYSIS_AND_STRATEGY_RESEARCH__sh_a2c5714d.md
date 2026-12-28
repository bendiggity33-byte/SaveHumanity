# Trade Analysis & Strategy Research — session sh_a2c5714d (2026-12-28, Issue #262)

**Kalshi DEMO only.** Read-only analysis of the canonical DB
(`data/savehumanity.db`, 193 signals / 10 trades / 36,181 ticks at snapshot
2026-12-28T05:53:56Z) plus the ESPN official finals feed
(`data/finals/official_finals_feed.csv`, 74 rows). Companion payloads:
`data/session_research_payload__sh_a2c5714d.json`,
`data/settlement_bridge_audit__sh_a2c5714d.json`,
`data/settlement_bridge_apply_on_copy__sh_a2c5714d.json`.
Daily slate: `reports/DAILY_SLATE_PRICE_TIME__sh_a2c5714d.md`.

> **Headline finding (P0 fixed as isolated module, not yet wired into the
> canonical cycle):** canonical settlement could *never* fire for a real
> trade. The canonical `games` table held **0 verified finals** (all 28 real
> games `scheduled/verified=0`, sourced from Kalshi event tickers), while the
> finals feed carried 74 quarter-consistent ESPN finals under disjoint ESPN
> ids. No join existed. The new `savehumanity/settlement_bridge__sh_a2c5714d.py`
> bridges them fail-closed (verified flag + quarter-sum check + unique
> team-pair match within ±1 day for UTC-vs-US-date tips): **7 of 8 resting
> trades are settleable now** (would-be PnL **+$4.60** on $16.40 cost). Proven
> end-to-end on a DB *copy* (7 settlements written, ledger chain `ok=True`);
> the canonical DB was not touched. Independent cross-verification: ESPN
> scoreboard API (`site.api.espn.com/.../scoreboard?dates=20261225`, fetched
> 2026-12-28) confirms feed row 401909097 exactly (NY 91 = 18+24+19+30; SA 93).

---

## 1. Every trade — reasoning, gates, outcome (ranked)

### 1a. Booked (exit-closed) trades — realized demo book

| Trade | Ticker | Entry | Exit rule | Booked PnL | Hold-to-final (verified) |
|---:|---|---|---|---:|---:|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | 125 @ $0.02 YES LAL | HARD_STOP (price ≤50% entry) | **−$1.25** | −$2.50 (PHI 126 @ LAL 104) |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | 6 @ $0.39 YES OKC | THESIS_INVALIDATED (EV_now<0 at $0.50) | **+$0.66** | +$3.66 (OKC 114 @ MIN 107) |

Realized booked: **−$0.59** (cost $4.84, ROI −12.2%). Exit lessons:
trade 1's HARD_STOP *saved* $1.25 vs holding; trade 2's thesis-invalidated
exit *forfeited* $3.00 — price rising through the model probability flipped
EV_now negative while the backed team was winning. Refining that exit
(see §7) is worth more than any sizing change.

### 1b. Resting trades — bridge verdicts from verified finals (would-be, not yet booked)

| Trade | Ticker | Entry | Verified final | Verdict | Would-be PnL |
|---:|---|---|---|---|---:|
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | 8 @ $0.29 | OKC 119 @ HOU 102 | win | **+$5.68** |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | 7 @ $0.35 | CHA 129 @ MIA 123 | win | **+$4.55** |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | 6 @ $0.37 | CHA 111 @ ATL 107 | win | **+$3.78** |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | 6 @ $0.36 | PHX 109 @ DAL 117 | loss | −$2.16 |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | 8 @ $0.29 | PHI 119 @ LAC 117 | loss | −$2.32 |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | 9 @ $0.27 | MIL 92 @ ORL 113 | loss | −$2.43 |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | 10 @ $0.25 | MEM 122 @ LAC 100 | loss | −$2.50 |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | 11 @ $0.21 | — (not in feed yet) | awaiting_final | — |

Would-be subtotal (7): **+$4.60** on $16.40 cost (ROI +28.0%). Combined
final-resolvable book (1a hold-counterfactual + 1b): 4 wins / 5 losses.
**The two books (booked exits vs hold-to-final) are never blended above.**

### 1c. The signal with no trade row (persistence loss, #182)

Signal 140 (TOR@ORL, 2026-12-26) is the **only** signal of 193 passing all
10 gates — and its demo order was one of the 4 confirmed-unrecorded orders
of lost cycle 52013461482 (Incident #182). Verified final: TOR 84 @ ORL 94 —
the YES-TOR position **lost**. The strictest gate profile in the sample
still lost; n=1, but it kills any "strict gates ⇒ edge" shortcut.

## 2. Validation gates — counterfactual admission (193 signals)

Rule for every row: ≥75% of the signal's weighted gates **and** the rule's
hard gates. Current canonical v2 slate path already applies
`slate_hard_gates()` = market-hard ∪ {AGREEMENT}
(`savehumanity/market_slate.py:313`, wired at :580) — the v1 trades below
predate that union.

| Rule | Admitted /193 | Of the 12 stored BETs |
|---|---:|---:|
| ACTUAL_STORED (v1 rules) | 12 | 12 |
| HARD2 (PROVENANCE+RISK_LIMITS) | 12 | 12 |
| MARKET_HARD (+EDGE_EV/EDGE_VS_MARKET) | 12 | 12 |
| SLATE_UNION (+AGREEMENT hard) | **1** | **1 (signal 140)** |
| STRICT (all 10 pass) | **1** | **1 (signal 140)** |

**All 10 traded signals failed AGREEMENT** (disagreement 0.167–0.522 vs
0.15 cap) yet passed 8–9/10 under v1. AGREEMENT-hard is the single
discriminating gate; edge-hard gates block none of the winners. Whether
AGREEMENT-hard *improves* ROI cannot be shown from outcomes (it blocks
3 would-be winners worth +$14.01 and 4 losers worth −$9.41 in §1b; net
blocked PnL −$4.60, i.e. the v1 bets were net-profitable hold-to-final
despite maximal disagreement — but booked exits turned that into −$0.59
realized on the closed pair, and 11/12 admission under maximal estimator
conflict is indefensible risk process regardless of this tiny sample).

| Gate | Pass rate (193 signals) |
|---|---:|
| CONCENTRATION / SAMPLE_MC / INJURY_RISK / LUCK_BAND / EVENT_INTEGRITY | 100% (never binding) |
| FRESHNESS | 88.1% |
| EDGE_VS_MARKET (market profile, 89) | 75.3% |
| AGREEMENT | 67.4% |
| LIQUIDITY | 47.2% |
| PROVENANCE | 46.1% |
| EDGE_EV | 30.6% |
| RISK_LIMITS | 21.8% (most-binding; units/daily-cap mechanics) |

## 3. 1-unit confidence staking — re-pricing is identity here

Re-pricing all 12 BET signals on the canonical ladder
(`staking.confidence_tier_units`, $10 unit): **every signal re-prices to
Low 0.25u — identical to stored units and contract counts.** High
disagreement correctly forced minimum size; sizing was never the leak.
Kelly cross-checks stored on trades (0.08–0.25) also sit below the low
tier. Conclusion: keep the ladder; performance work belongs in gate
admission + exit rules, not stake sizing, until a High/Medium-tier
population exists.

## 4. Calibration (n=9 final-resolvable trades — exploratory only)

| Estimator | Log-loss | Brier |
|---|---:|---:|
| Model (stored `model_prob`, market-blended) | 0.6182 | 0.2148 |
| Market (`market_prob`) | 0.6236 | 0.2280 |

Model is marginally better on 9obs (4W/5L) — **not a skill claim**. Note
signal 81 stored `market_prob=0.0` (empty-book artifact) which poisons its
market log-loss; fix upstream (flagged L24).

## 5. Time × price (36,181 ticks; moves are gap-filtered ≤1h pairs)

| Seconds-to-close bucket | Ticks | Median \|Δmid\| $ | Mean \|Δmid\| $ | Mean mid |
|---|---:|---:|---:|---:|
| >7d | 5,194 | 0.005 | 0.137 | 0.316 |
| 1–7d | 29,167 | 0.010 | 0.142 | 0.187 |
| 1h–1d | 1,712 | 0.010 (n=1 pair) | 0.010 | 0.027 |
| 0–1h | 79 | 0.040 | 0.102 | 0.515 |
| ≤0s | 29 | 0.140 (n=1 pair) | 0.140 | 0.472 |

Findings: (1) typical hourly repricing is ~½–1¢ far from close, ~4¢ in the
final hour — means are jump-tail dominated; (2) the collector almost never
samples near close (79 ticks <1h of 36k) because demo `close_time` sits
days after resolution — **seconds-to-exchange-close is the wrong clock**;
resolution-relative sampling is the redesign (§7); (3) far-from-close books
are longshot-heavy (mean mid 0.19 at 1–7d).

### ≥$0.10 jumps (4,242 flagged; 3,230 resolution-like 0→0.99 artifacts separated; 1,012 genuine; only 21 carry stored news URLs)

Top genuine jumps are live-game repricing cascades (2026-12-25/26):
LeBron James 12+ rebounds 0.08→0.895 (+0.815); OKC@MIN game pair
MIN 0.665→0.045 / OKC 0.335→0.955 at 03:15:57Z (one stored Google-News URL);
DEN@GSW pair 0.455→0.985 / 0.545→0.02 at 05:57:44Z; Brandon Williams 4+
rebounds 0.15→0.72. Full 12-row table with per-jump news/search links:
payload `time_price.top_genuine_jumps` (search links are queries, labelled
as such — no article was fetched or claimed). Pattern: paired YES/NO-game
jumps at identical timestamps = final-seconds win-prob collapse, the
cleanest time-price signature in the archive.

## 6. Weather markets

Canonical weather tables contain **only seed-synthetic duplicates**
(6× `KXHIGH-SEED-DEMO`, identical 58.5→61.0→60.2°F revision pattern,
0 actuals). No live forecast-revision study is possible today; 120
weather-category demo markets exist in the ingest (0 open at snapshot —
daily markets had closed). The revision→price protocol already lives in
`savehumanity/weather.py`; the missing piece is live revision ingestion
(flagged L25). No weather trade was taken; no weather PnL exists to report.

## 7. Rankings by event type

Only one event type has outcomes: **NBA moneyline, SH-STRAT-005-v1**
(2 booked: −$0.59; 7 bridge would-be: +$4.60). NFL/NCAAF/NCAA trades: none
booked. Strategy ranking is therefore degenerate — stated plainly rather
than padded. Signal supply by league exists (NBA-dominant slate), outcomes
do not. First non-NBA gated trade with a verified final will change this
table more than any re-analysis of the current 9.

## 8. Questions that would most increase performance (prioritized)

1. **Exit-rule value:** does THESIS_INVALIDATED-on-price-rise destroy
   winner payoff systematically (trade 2: −$3.00 vs hold)? Test over the
   tick archive: exit variants (price-only, EV+price-direction,
   time-stop) scored hold-to-final on all 9 resolvable trades + counterfactual
   tick paths.
2. **AGREEMENT threshold:** is 0.15 right? Winners here had disagreement
   0.167–0.29; losers overlap fully. With n=9 no threshold is estimable —
   how many *settled* signals (all leagues) before re-fitting, and should
   disagreement gate size (already does) instead of admission?
3. **Resolution-time sampling:** what do near-tip books look like if the
   collector samples by seconds-to-tip/final instead of exchange close?
   (Current <1h-to-close sample: 79 ticks — unusable.)
4. **Bridge wiring ownership:** who applies `apply_bridge` in the canonical
   cycle (integration agent, #88/#182 persistence fix), and does the
   canonical cycle then settle trade 10 (CLE@BOS) automatically when its
   final posts?
5. **Market_prob=0 hygiene:** how many signals carry empty-book 0.0/1.0
   market probs (signal 81), and do any admissions depend on them?
6. **Weather ingestion:** which live NWS station series map to demo
   KXHIGH/KXLOW tickers, and what revision cadence gives a usable
   Δforecast→Δprice sample?
7. **9-of-10 props:** player-prop signals exist (5,018 open props in slate)
   but zero prop trades/outcomes — what provenance (per-player game logs)
   unlocks the first prop book?
8. **RISK_LIMITS mechanics:** 21.8% pass rate is the binding gate — is that
   genuine risk control orunits-bookkeeping artifacts from seed rows?

## 9. Limitations added by this session (see LIMITATIONS L23–L26)

- L23 Settlement id-space disconnect (fixed as isolated bridge; canonical
  wiring = integration owner). Canonical DB still shows 0 settlements.
- L24 `market_prob=0.0` empty-book artifact on signal 81.
- L25 Weather canonical tables seed-only; no live revision study possible.
- L26 Demo close_time lags resolution by days — slate/time-price clocks
  must be resolution-relative; decided-but-open demo rows pollute counts.
- Sandbox egress: Kalshi demo *public* markets GET verified via fetch tool
  (2 markets returned, fields as expected); authenticated portfolio/orders
  remain Actions-secrets-only (no `gh secret list` access — 403 as before).
  No demo order was placed by this session (drift: none authorized —
  settlement of *existing* book was the task; new bets await wiring).

## 10. Verification performed

- 14 bridge tests + 4 research tests pass (`tests/test_*__sh_a2c5714d.py`).
- Dry-run on canonical DB (ro): 7 settleable, +$4.60, canonical DB hash
  unchanged (settlements still 0 after audit).
- `--apply` on DB **copy**: 14 games updated, 7 settled via canonical
  settler, settlements table correct, `verify_chain ok=True`, idempotent
  re-apply settles nothing new.
- ESPN scoreboard fetch independently confirms one bridged final exactly.
- Kalshi demo public endpoint probe: HTTP success via fetch tool.
