# CATEGORY EXPANSION RESEARCH — weather, culture, elections, politics, mentions (sh_b5c12721)

Session branch: `arena/b5c12721-savehumanity` (base `ad88931`). Date of record: 2026-12-28 (session date).
Artifacts: `savehumanity/category_audit__shb5c12721.py`, `tests/test_category_audit__shb5c12721.py`,
`data/category_audit__shb5c12721__results.json`, `reports/CATEGORY_AUDIT_2026-12-28__shb5c12721.md` (full sweep tables).

> **Scope honesty.** The DB has **0 settlements and 0 market_resolutions**. Every P&L number below is
> **mark-to-market (MTM)** from recorded ticks, not verified YES/NO settlement ROI. Results are **in-sample**
> except the chronological development/test split, which is the only held-out check available today.

---

## 1. Verdict (short)

1. **The requested expansion categories are not yet measurable from the DB.** Weather, Culture, Politics,
   and Mentions have only 607 / 286 / 47 / 29 re-mapped markets, and essentially no price history or jump
   events; Elections has **0 markets** in the DB. Weather has 37 tickers with ticks and **0** jumps; Culture
   has 1 jump; Politics 2; Mentions 4 (all below the 30-sample floor). No category-specific ROI claim is
   supported for these five yet.
2. **Stored `markets.category` is stale.** 11,500 rows are stored as `Other`; re-deriving with the canonical
   `config.categorize_series` maps them to Crypto (3,467), Multivariate/MVE (1,959), Soccer (1,288), Esports
   (1,254), Weather (487), Intl Basketball (700), NHL (353), and others. Every category report here uses the
   re-derived category. Downstream code that reads the stored column under-counts Weather 120 vs 607 and
   Mentions 8 vs 29.
3. **In-sample, the jump-reversal ("FADE") effect is real on the sports categories and does not vanish
   out of sample at the ungated level.** Full-sample ungated FADE on all 3,024 jumps with a subsequent tick:
   mean MTM **+0.039 / unit**, win **60.8%** (Wilson 95% 59.1–62.6%), event-clustered t **6.63** (332 event
   clusters), ROI on cost **+8.4%**. Next-tick horizon: mean **+0.037**, win **63.6%**, clustered t **7.07**.
4. **Adding gates does not reliably improve the result out of sample.** Gate 2 (active market) lifts the
   full-sample FADE mean to +0.068 and holds in the test half (+0.038, clustered t 2.6). Adding gates 3–4
   collapses the edge to +0.006 to +0.007 in the full sample, and in the test half the k=4 result is
   **−0.0001** (no edge). This is the overfitting pattern the directive warns about; it is preserved below,
   not tuned away.
5. **Hit rate decays from development to test** on the ungated universe: 67.9% → 53.8%. Mean delta
   holds (+0.033 → +0.045) because the test half contains larger moves, so the effect is not gone but its
   consistency is weaker than the headline suggests.
6. **No demo trades were placed and none are recommended from this work.** Category-specific validation
   gates are now defined and frozen, but the sample is not yet large enough (≥30 gated jumps and ≥10 event
   clusters) for any category except NBA, NFL, Esports, NCAA Football, and Soccer (and even those only for
   the ungated / k≤2 rows).

---

## 2. Category coverage and liquidity (re-derived categories)

| Category | Markets | Two-sided | Active (vol/OI) | Tickers w/ ticks | Jumps ≥$0.10 | News verified / failed | Sufficiency |
|---|---:|---:|---:|---:|---:|---|---|
| NBA | 13,107 | 834 | 526 | 2,970 | 2,949 | 2,617 / 332 | ENOUGH_RAW_JUMPS |
| NFL | 5,529 | 444 | 201 | 835 | 373 | 293 / 80 | ENOUGH_RAW_JUMPS |
| Esports | 1,525 | 23 | 12 | 1,156 | 634 | 629 / 5 | ENOUGH_RAW_JUMPS |
| Soccer | 1,339 | 18 | 19 | 454 | 50 | 50 / 0 | ENOUGH_RAW_JUMPS |
| Intl Basketball | 745 | 5 | 0 | 411 | 113 | 113 / 0 | ENOUGH_RAW_JUMPS |
| NCAA Football | 633 | 17 | 39 | 81 | 76 | 76 / 0 | ENOUGH_RAW_JUMPS |
| NCAA Men's Basketball | 664 | 7 | 13 | 40 | 7 | 7 / 0 | EXPLORATORY_ONLY |
| NCAA Women's Basketball | 631 | 0 | 1 | 4 | 0 | — | PRICE_HISTORY_NO_JUMPS |
| **Weather** | **607** | 35 | 35 | 37 | **0** | — | PRICE_HISTORY_NO_JUMPS |
| Commodities | 315 | 9 | 8 | 66 | 0 | — | PRICE_HISTORY_NO_JUMPS |
| **Culture** | **286** | 0 | 0 | 3 | 1 | 1 / 0 | EXPLORATORY_ONLY |
| Economics | 120 | 1 | 1 | 9 | 0 | — | PRICE_HISTORY_NO_JUMPS |
| **Politics** | **47** | 6 | 7 | 18 | 2 | 2 / 0 | EXPLORATORY_ONLY |
| **Mentions** | **29** | 6 | 2 | 7 | 4 | 4 / 0 | EXPLORATORY_ONLY |
| **Elections** | **0** | — | — | — | — | — | NO_MARKETS_IN_DB |
| Crypto | 3,822 | 1 | 0 | 63 | 0 | — | PRICE_HISTORY_NO_JUMPS |
| Multivariate (MVE) | 1,959 | 0 | 1,545 | 1,546 | 0 | — | PRICE_HISTORY_NO_JUMPS |

Sufficiency labels: `ENOUGH_RAW_JUMPS` means ≥30 raw jumps before gates. It does not mean the gated sample is
large enough. Gates remove most rows (see §4).

Synthetic contamination: 6 NBA, 1 NFL, 1 NCAAM markets carry a `SEED` marker. Gate G1 removes them.
Weather has 0 synthetic markets in the table but 6 synthetic `weather_events` rows (`KXHIGH-SEED-DEMO`) and
18 synthetic `weather_revisions`; those seed rows are not evidence (see §6).

**Weather / culture / elections / politics / mentions coverage gaps (direct from the DB):**
* Weather: the 120 KXHIGH/KXLOW city markets (20 series × 6 rows) all carry 0 volume and 0 open interest. The
  35 active Weather markets are all `KXRAINSHARD2` rows, and they have no recorded jumps. Forecast observations
  and NWS actuals are not in the DB (`weather_actuals = 0`). Only 6 synthetic weather events exist.
* Culture: 3 YouTube-view markets (`KXYTVIEWSHIGH`, Ariana Grande, Jan 2027 window) plus 265 `KXYTVIEWSHIGH` /
  18 `KXYTVIEWSW` / 3 `KXARTISTSTREAMSY` rows are re-mapped to Culture. Only 3 tickers have price ticks.
* Mentions: `KXTRUTHSOCIALD` (daily post counts) and `KXTRUTHSOCIAL` (weekly post counts) plus `KXTRUMPPHOTO`.
  Bucket rows exist for each daily and weekly window, but only 7 tickers have ticks. On the sampled
  `KXTRUTHSOCIALD-26DEC28` rows most buckets show zero bid and zero volume, so the book is thin.
* Politics: `KXTRUMPACT`, `KXTRUMPAPPROVE`, `KXAPRPOTUS`, `KXVHAPRPOTUS`, `KXTRUMPNOMNUM`, `KXACTBLUETOP`,
  `KXEOWEEK`. 6 two-sided books and 18 tickers with ticks.
* Elections: **no markets in the DB**, even though the category probe (`reports/CATEGORY_REACHABILITY__sh41d75d7f.md`)
  saw 19,959 open Elections markets on the public API and documents Elections as a geo-block category. The
  ingestion path does not currently pull them; see FLAGGED FOR REVIEW.

---

## 3. Category-specific validation-gate framework (frozen spec `catgate_v1__shb5c12721`)

Spec SHA-256 (final, includes the t-stat guard added below): `5a71cb70fe8d91826ef91b174508f743c62e3b41fc12094fc5d219ff2460b63f`.
Universe: `price_moves` with |move| ≥ $0.10 and a subsequent valid tick (outcome-observable, n = 3,024 of 4,242 jumps).

| Gate | Rule | Pass rate (full universe) |
|---|---|---:|
| G1 real source | market and tick source contain no SEED marker | 1.000 |
| G2 active market | snapshot volume > 0 or open interest > 0 | 0.275 |
| G3 two-sided tight | snapshot bid > 0, ask > 0, bid ≤ ask, spread ≤ 0.05 | 0.252 |
| G4 entry band | entry price in [0.10, 0.90] | 0.933 |
| G5 clean jump | prior valid tick exists and \|prior − from\| ≤ 0.02 | **0.000** |
| G6 subsequent tick | a valid tick exists after the move | 1.000 |
| G7 time to close ≥ 1h | seconds_to_close at matched tick ≥ 3600 | 0.999 |
| G8 news verified | news_status not PENDING / NEWS_FETCH_FAILED | 0.888 |
| G9 isolated move | previous move on same ticker > 3600 s earlier (or none) | 0.648 |
| G10 strong move | \|move\| ≥ 0.15 | 0.936 |

Arms: **FADE** (bet against the jump) and **FOLLOW** (bet with it), 1 unit each. MTM delta is measured to the
final recorded tick. Cost basis is the entry price (YES side) or 1 − entry (NO side). Gates are cumulative prefixes k = 0..10.

**Why G5 is a post-hoc exploratory variant.** G5 passes 0 of 3,024 jumps. Price history almost never begins
before a jump, so "clean jump" cannot be verified with current sampling. A sweep that includes G5 is empty
for every k ≥ 5. The primary spec is kept unchanged and reported as-is. The variant `exploratory_waive_G5`
drops G5 and is labeled exploratory, because it was added after seeing that G5 fails everything. Its results
must not be used as confirmatory evidence.

**Statistic guard (audit trail).** The first run of the t-stat code produced an event-clustered t-stat of 1.53–7.67
for categories with 4–11 event clusters (e.g., Tennis, 4 clusters, naive t 3.92, clustered t 7.67). Clustered
t is unreliable with few clusters, so the framework now reports it only when n_event_clusters ≥ 10. This changed
the spec hash (from `3eb735fd…` to `5a71cb70…`). It is a statistics guard, not a threshold change, and no
strategy threshold was altered.

---

## 4. Results

### 4a. Full-sample sweep, primary spec (FADE, final-tick MTM, 1 unit)

| k gates (cumulative) | n | events | mean Δ | win | t (naive) | t (event-clustered) | ROI on cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 (matched universe) | 3,024 | 332 | **+0.0389** | 60.8% | 13.84 | **6.63** | +8.4% |
| 1 (+G1) | 3,024 | 332 | +0.0389 | 60.8% | 13.84 | 6.63 | +8.4% |
| 2 (+G2 active) | 833 | 78 | **+0.0676** | 54.5% | 9.77 | 5.10 | +16.0% |
| 3 (+G3 tight) | 427 | — | +0.0055 | 44.3% | 1.39 | 1.69 | +1.1% |
| 4 (+G4 band) | 386 | — | +0.0074 | 47.7% | 1.70 | 1.82 | +1.4% |
| 5–10 | 0 | — | — | — | — | — | — (G5 empty) |

Per-category at k = 0 (primary universe, same jumps):

| Category | n | events | FADE mean Δ | win (Wilson 95%) | t (naive) | t (clustered) | ROI | Verdict |
|---|---:|---:|---:|---|---:|---:|---:|---|
| NBA | 2,107 | 132 | +0.0409 | 57.2% (55.1–59.3) | 11.2 | 5.37 | +8.8% | Consistent, ungated |
| NFL | 297 | 28 | **+0.0876** | 65.7% (60.1–70.8) | 8.4 | 3.53 | +23.3% | Strong, small clusters |
| Esports | 461 | 137 | +0.0078 | 75.1% (70.9–78.8) | 3.32 | 2.37 | +1.6% | Hit rate high, edge small |
| NCAA Football | 75 | 11 | +0.0119 | 49.3% | 1.88 | 1.53 | +2.5% | Not significant |
| Soccer | 27 | 8 | +0.0172 | 44.4% | 0.65 | 1.00 | +2.7% | Underpowered (n<30) |
| Intl Basketball | 33 | 6 | −0.0036 | 97.0% | −0.31 | −0.63 | −0.7% | Negative MTM, n<30 |
| Tennis | 17 | 4 | +0.0029 | 52.9% | 3.92 | n/a (<10 clusters) | +0.6% | Underpowered |
| Politics | 2 | 1 | +0.0025 | — | 1.0 | n/a | +0.5% | Insufficient |
| Mentions | 1 | 1 | −0.0100 | — | — | n/a | −2.3% | Insufficient |
| Weather, Culture, Elections, Economics, Commodities, Crypto, MVE, NHL, NCAA Women's BB | 0 | — | — | — | — | — | — | No jumps; no outcome |

### 4b. Chronological development / test split (pseudo out-of-sample; not used to pick k)

| Part | k | n | FADE mean Δ | win | clustered t |
|---|---:|---:|---:|---:|---:|
| development | 0 | 1,512 | +0.0327 | 67.9% | 4.99 |
| **test** | **0** | 1,512 | **+0.0451** | **53.8%** | 5.08 |
| development | 2 | 469 | +0.0910 | 59.5% | 5.18 |
| **test** | **2** | 364 | **+0.0376** | 48.1% | 2.60 |
| development | 4 | 132 | +0.0217 | 47.7% | 2.46 |
| **test** | **4** | 254 | **−0.0001** | 47.6% | −0.70 |

Reading: the ungated effect (k=0) survives the split in mean delta, but the hit rate drops 14 points, which is
a decay signal. The gate-2 edge halves but stays positive. The gate-4 configuration, which looked like a
+0.007 edge in-sample, has **no out-of-sample edge**. This is the strongest overfitting evidence in this
session and is recorded as an unsuccessful configuration (see §5).

### 4c. Exploratory variant `exploratory_waive_G5` (NOT primary; post-hoc)

Waiving G5 keeps the sweep non-empty. Its k=2 row equals primary k=2 (G1–G2), and its k=3 and k=4 rows are the
same G1–G4 subset as the primary, so they carry the same collapse (ALL k=3: +0.0055; k=4: +0.0074). Variant rows
for k ≥ 5 drop G5 and add G6–G10 (not reported above; see `reports/CATEGORY_AUDIT_2026-12-28__shb5c12721.md` §4).

### 4d. Consistency with the earlier replay

The prior `time_price_replay__shb5c12721` reported next-tick FADE win 63.6%, mean +0.0373, cum. PnL +$112.9 on
the same 3,024 jumps. This audit reproduces those numbers (next-tick FADE: win 63.6%, mean +0.0373, clustered
t 7.07), which validates the audit's outcome-matching logic against the independent replay code.

### 4e. Market-level MTM is not settlement P&L

Ungated FADE at the final tick is a reversion-to-last-price measure. A near-0/1 final tick on a resolved market
would partly encode the settlement, so some of the MTM edge could be settlement convergence rather than tradable
reversion. This is unresolved until `settlements` / `market_resolutions` are populated (both are empty).

---

## 5. Unsuccessful and rejected experiments (preserved)

* **G5 "clean jump" (prior tick within 0.02 of the jump's from-price)**: 0 of 3,024 pass. Structural: price history
  almost never precedes the jump. Kept in the primary spec as a failing gate; the only remedy is data collection
  (denser pre-move ticks), not threshold changes.
* **Gate 3–4 stack (tight spread + entry band)**: edge falls from +0.068 (k=2) to +0.006–0.007 (k=3–4) in-sample
  and to ≈0 out-of-sample (test k=4 = −0.0001). Rejected as a configuration.
* **Intl Basketball FADE**: 97% win rate but negative mean MTM (−0.0036, n=33, 6 event clusters). Classic
  "many small wins, one large loss" profile that a win-rate-only leaderboard would have hidden. Kept as a flag.
* **Follow-the-jump (momentum) across categories**: FOLLOW mean is exactly −FADE by construction (mirror MTM). It
  carries no independent information; any "FOLLOW wins" claim is the same finding with the sign flipped.
* **Weather forecast-revision event study**: the only weather revision data in the DB is synthetic (`KXHIGH-SEED-DEMO`,
  18 revisions, 6 events; beta and correlation are `None`). It is excluded as evidence.

---

## 6. Lessons learned

1. Category coverage is the binding constraint, not strategy design. Five of the requested categories have no
   or near-zero jump history in the DB. Collection must come before category ROI claims.
2. The stored `markets.category` must not be used for category analysis; re-derive with `config.categorize_series`.
   Stale categories hid 487 weather and 1,288 soccer markets in `Other`.
3. Gate count alone does not improve out-of-sample results. The gate that matters is "active market" (G2), which
   partly removes stale-quote artifacts. Tight-spread and band gates remove real signal along with noise.
4. Per-move t-stats overstate significance on sports data, because many props share one game. Event-clustered
   t-stats cut the NBA t from 11.2 to 5.4 and NFL from 8.4 to 3.5. Use clustered statistics for claims.
5. Win rate and mean delta can move in opposite directions across splits (Intl Basketball, and the ungated
   set between development and test). Both must be reported together.

---

## 7. SUGGESTIONS & IMPROVEMENTS

| # | Proposal | Evidence | Status |
|---|---|---|---|
| S1 | Make `categorize_series` the source of truth: backfill `markets.category` from the canonical mapping (read-write migration, separate change) | §2: 11,500 stale `Other` rows | Proposed; not applied (canonical-table write) |
| S2 | Ingest Elections markets (public GET, same probe path) and verify reachability from the scheduled runner | 0 Elections markets in DB; 19,959 open on API | Proposed; needs runner-side verification |
| S3 | Collect pre-move tick history (denser sampling around jumps) to make G5 testable | G5 = 0/3,024 | Proposed; data-collection change |
| S4 | Populate `settlements` / `market_resolutions` from verified Kalshi resolutions so MTM can be replaced by settlement ROI | 0 rows; §4e | Proposed; highest priority for ROI validity |
| S5 | Add weather actuals: NWS observation ingestion from the scheduled GitHub Actions runner (sandbox egress does not reach api.weather.gov) | `weather_actuals = 0` | Proposed |
| S6 | Pre-register `catgate_v2` that drops the gate-3/gate-4 stack and keeps G2, then test it only on post-2026-12-28 data | §4b test-half k=4 = −0.0001 | Proposed; freezes before any new data |
| S7 | Track FADE hit-rate drift over rolling windows (development→test decay of 14 pts) and alert if it passes below 50% | §4b | Proposed |
| S8 | Report event-clustered t as the headline significance measure in the leaderboard | §6 item 4 | Adopted in this audit |

No S-item changed a live workflow, a canonical table, or a demo order path in this session.

---

## 8. FLAGGED FOR REVIEW

1. **Demo trading not exercised.** Zero demo orders were placed or reviewed in this session. No credential was
   used. Category gates are not yet approved for execution.
2. **MTM, not settlement, ROI.** `settlements = 0`, `market_resolutions = 0`. All ROI here is recorded-tick MTM.
3. **In-sample design.** The gate framework was designed on the same DB used for the earlier replay. Only the
   chronological split is held out. The test-half decay is an open warning, not a resolved result.
4. **Post-hoc variant.** `exploratory_waive_G5` was added after G5 was observed to fail 100%. Treat it as
   exploratory.
5. **Spec hash changed once** (`3eb735fd…` → `5a71cb70…`) when the clustered-t guard was added after the Tennis
   observation. No threshold changed; both hashes are recorded here.
6. **Elections absent.** No Elections markets in the DB although the public probe sees them; the ingestion path
   likely excludes them. Geo-block status for Elections/Politics/Mentions/Culture is documented in the probe report
   but not tested from the scheduled runner.
7. **Sandbox egress limits.** The sandbox allows only github.com, codeload, api.github.com, registry.npmjs.org,
   pypi.org, and files.pythonhosted.org. It cannot reach Kalshi or api.weather.gov, so no live category data was
   fetched here. All numbers come from the existing DB and the existing probe artifacts.
8. **News lookup failures.** 414 of 4,242 jumps (≈9.8%) have `NEWS_FETCH_FAILED` (HTTP 429/503). G8 removes them,
   but the removal may not be random (failures cluster in busy periods).
9. **Sandbox clock.** The audit's `generated_at` stamp reads 2026-12-29T02:44Z UTC, while the session date is
   2026-12-28. The file names use the session date. Timestamps in JSON are authoritative; reconcile before publishing.
10. **Canonical category column.** Reports read by downstream dashboards may still use the stale stored category
    (see S1).
11. **Weather synthetic rows.** `weather_events` and `weather_revisions` contain only `SEED`/synthetic rows; the
    weather event study is not evidence until real forecasts and actuals are collected (S5).

---

## 9. Reproduce

```bash
cd /home/user/SaveHumanity
python3 -m unittest tests/test_category_audit__shb5c12721.py tests/test_strategy_bench__shb5c12721.py tests/test_time_price_replay__shb5c12721.py
python3 -m savehumanity.category_audit__shb5c12721
```

Read-only: opens `data/savehumanity.db` in SQLite read mode through `sqlite3.connect`, writes only the two outputs
above, and never calls a Kalshi or NWS endpoint.
