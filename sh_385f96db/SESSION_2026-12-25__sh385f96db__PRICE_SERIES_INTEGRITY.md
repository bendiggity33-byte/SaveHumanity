# SESSION REPORT — price-series & move-feed integrity (branch `arena/385f96db-savehumanity`)

_Session: 2026-12-25 · Base commit `e9af9f13` · Claim: Issue #87 · Mode: audit + repair + verification, autonomous, no manual input._
_Scope: `savehumanity/price_tracker.py`, `savehumanity/pipeline.py` (`_record_price_ticks`), `savehumanity/reports.py`, `savehumanity/validation.py`, `savehumanity/dashboard.py`, one new test file. Canonical `reports/`, `docs/`, `data/*.db` were NOT overwritten — all runs used `/tmp` copies per Issue #87._

---

## 1. Headline finding

The project's price × time record — the foundation of every claim about convergence, jump detection and edge — **was mostly not prices.**

| Tick-store metric | Ticks | Share |
|---|---|---|
| Total ticks stored | 40,327 | 100.0% |
| Live two-sided book (0 < bid ≤ ask < 1) | 866 | **2.1%** |
| Empty book reported as bid 0 / ask 0 | 25,203 | 62.5% |
| Empty book reported as bid 0 / ask 100¢ | 12,490 | 31.0% |
| **Dead-book ticks averaged into a "price"** | **39,461** | **97.9%** |

Averaging an empty book produced `mid = (0 + 0)/2 = $0.00` or `mid = (0 + 100)/2 = $0.50`. Those pseudo-prices
were written to `price_ticks` for **every market row** on every poll (9,981 markets, of which only ~111 have a
two-sided book at any moment).

Consequence: 240 rows in `price_moves` claimed a "≥ $0.10 jump", and **226 of them (94.2%) were first-quote or
empty-book artifacts** — 219 started from exactly `$0.00`, 174 landed on exactly `$0.505`. The
"jump ≥ $0.10 with news link" feature, the time-to-close decay study and any liquidity-based gate were all
measuring listing noise.

### Audit of the logged move feed (retro-classified, nothing deleted)

| Class | Moves | Meaning |
|---|---|---|
| `OPEN_BOOK_ARTIFACT` | 219 | baseline quote is an empty book (no bid/ask) |
| `WARMUP` | 6 | whole series younger than the 600 s baseline rule |
| `YOUNG_SERIES` | 1 | baseline is the first tick of a series that appeared inside a 20-minute window |
| `REAL_MOVE` | 14 | established live quote repriced ≥ $0.10 |

Historical rows are retained as audit trail (never deleted) and are excluded from event counts.

---

## 2. What was changed (all pre-registration-safe; no thresholds loosened)

1. **`price_tracker.live_book_mid()` / `record_tick()`** — a mid is stored only when the book is genuinely
   two-sided (`0 < bid ≤ ask < 1`). Otherwise `yes_mid` is `NULL` and `last_price` falls back to the mid.
   Dead books are no longer representable as $0.00 / $0.50 prices.
2. **`price_tracker.classify_move()`** — every moved tick is classified `REAL_MOVE` / `OPEN_BOOK_ARTIFACT` /
   `WARMUP` / `YOUNG_SERIES` / `NO_BASELINE` / `NO_HISTORY` from its own baseline history.
3. **`price_tracker.detect_moves()`** — a move is logged only from an established live baseline
   (≥ 600 s old, live two-sided book, not the first observation of a short series). Suppressed scans are counted
   in a `diag` dict (`scanned / logged / warmup / open_book / young_series / below_threshold / duplicate /
   no_price / thin_series`) and surfaced in the run summary as `price_move_scan` — the feed cannot silently
   regress without the counters showing it.
4. **`pipeline._record_price_ticks()`** — ticks only markets with a live book; the rest are counted as
   `price_ticks_skipped_no_book` (a liquidity statistic) instead of written as prices. This also stops ~10k
   junk rows per 15-minute cycle.
5. **`price_tracker.audit_logged_moves()`** — retro-audit of persisted moves, used by reports and the dashboard.
6. **`price_tracker.time_price_decay()`** — per-hour |Δmid| bucketed by hours-to-close, with dead-book ticks
   excluded and never bridged (a dead-book gap is not a price move).
7. **`validation.gate_counterfactual()`** — replays every logged signal's 10 gate outcomes and answers "if this
   one gate had passed, would the signal have cleared ≥ 75 % **and** both hard gates?". `RISK_LIMITS` is never
   patched in a scenario; forcing a hard safety gate is exactly what the gate exists to prevent.
8. **Reports** — `PRICE_TIME_RESEARCH.md` gained the move-feed audit, artifact clusters, the tick book-quality
   audit and a 5-hypothesis table with the statistic used for each. `RANKINGS.md` gained an event-type ranking
   that works at settled-n = 0 (built from the signal layer), the gate funnel, the single-gate repair table and
   the two-gate scenarios. `SUGGESTIONS_AND_CHANGES.md` / `LIMITATIONS.md` carry the v3 entries.
9. **Dashboard** — new `docs/integrity.html` page ("Data Integrity") plus nav entry, so the book-quality and
   move-class numbers are visible instead of buried.
10. **Tests** — `tests/test_price_move_integrity__sh385f96.py` (7 tests): dead books never become prices,
    listing artifacts suppressed, warm-up suppressed, genuine move logged and classified `REAL_MOVE`,
    legacy artifacts classifiable after the fact, decay buckets ignore dead books, and the counterfactual never
    credits an edge-gate repair or patches a hard gate.

---

## 3. Verification performed

| Check | Result |
|---|---|
| `python3 -m pytest tests/ -q` | 1 failure before the fix (stale `file_registry.json`), **0 failures after** the registry rebuild |
| New tests (`tests/test_price_move_integrity__sh385f96.py`) | **7 passed** |
| Isolated seed pipeline (`--mode seed`, DB copy, `/tmp/sh385_artifacts`) | runs clean; 9 reports + 9 dashboard pages + `dashboard_data.json`; registry 28 files, 0 collisions |
| Report content spot-checked | artifact clusters, book-quality table, decay table, gate funnel and counterfactual all populate with real DB values |
| Demo-only invariant | untouched: no non-demo host is reachable from the client; zero orders were sent this session |

### What the reports now say (isolated seed run, synthetic data)

- Signals: 80 (56 committed + 24 from seed runs). Bets allowed: **0**. Gate histogram: 6/10 → 30, 7/10 → 20, 8/10 → 30.
- Binding gate: **PROVENANCE alone would unlock 30 signals (37.5 %)**; no second gate binds (every two-gate combo
  also equals 30). `EDGE_EV` repair unlocks 0 while PROVENANCE fails — a hard gate masks edge improvements, which
  is exactly why the counterfactual refuses to patch hard gates.
- Event-type selection ranking: NBA n = 60, median 8/10 gates, mean EV **−$0.0798**; NCAA MBB n = 10, mean EV
  +$0.0037; NFL n = 10, mean EV −$0.0747. **Negative mean EV is itself a finding**: on synthetic inputs the
  estimator is not finding edge, which the gates correctly refuse to trade.

---

## 4. LIVE verification (GitHub Actions → real Kalshi DEMO API, 2026-12-25T23:50Z)

The fix was verified against the live demo API, not just fixtures. Workflow:
`.github/workflows/price-integrity-probe__sh385f96db.yml` (read-only, its own concurrency group,
`permissions: contents: read`), run
[51866276267](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/51866276267).

| Live probe metric | Value |
|---|---|
| Markets ingested this cycle | 4,316 |
| Markets with a two-sided book | **162 (3.8%)** |
| Markets with bid 0 / ask 0 | 3,690 (85.5%) |
| Markets with bid 0 / ask 100¢ | 246 (5.7%) |
| Ticks written | **162 — every one a live-book quote, 0 without a mid** |
| Move scan | 162 scanned / 0 logged / 162 `thin_series` (first observation, correctly not a move) |

This closes the loop on the diagnosis: on fresh live data **96.2 % of listed markets have no book**, and before
this fix every one of them produced a fake $0.00 / $0.50 price every 15 minutes. The probe also confirms the
Kalshi DEMO API and the Actions secrets work end-to-end (markets were ingested successfully from the runner).

Because agent sandboxes cannot read Actions logs or artifacts (Azure blob egress is blocked), the probe
publishes its report as a **self-updating, marker-tagged comment on Issue #87** — verified readable via the API.

---

## 5. Live-trading state (unchanged, and why)

- Zero demo trades placed, by design: `PROVENANCE` fails 0/56 on committed signals (official ingest has never
  landed — `stats.nba.com` times out from Actions too, see `LIMITATIONS.md`), and the sandbox has **no egress**
  to `*.kalshi.co` / `stats.nba.com` (TLS EOF re-confirmed this session).
- Last verified read-only auth: `data/auth_checks/latest_auth_check.json` — `authenticated: true`,
  `exchange_status_ok: true`, `2026-12-25T21:32:34Z`.
- Canonical workflow `51864640502` remained `in_progress` for the whole session (stale runner); status could not
  be confirmed, so **no claim of a green canonical cycle is made here**.

---

## 6. Open questions raised by this work (added to `reports/OPEN_QUESTIONS.md` reasoning)

1. With a ~2 % live-book rate, what is the true tradeable universe per cycle? Should the collector follow
   *game-linked* markets only, so ticks concentrate where signal generation happens?
2. Does the 600 s baseline rule suppress real news jumps on thin markets (bid 0 / ask 5¢ then repricing)?
   Measure: fraction of `open_book` suppressions later confirmed by a genuine ≥ $0.10 move inside 30 minutes.
3. Are identical `$0.50` mids from 0/100 books ever a real "no opinion" price on Kalshi? If the API exposes an
   explicit empty-book marker, `live_book_mid` must read it instead of inferring from prices (flagged for review).
4. After PROVENANCE is genuinely repaired (official ingest), does the negative mean EV on NBA signals persist?
   If yes, the estimator — not the gate — is the problem.

---

## 7. Next actions (for the next session, in order)

1. Confirm the canonical cycle's book-quality table appears in `docs/integrity.html` and that
   `price_move_scan` counters show `open_book > 0` and `logged` small — that is the fix proving itself on live data.
2. Narrow the tick universe to game-linked markets + live-book markets, then re-run the decay study with ≥ 24 h of
   genuine quotes.
3. Repair PROVENANCE end-to-end (official ingest inside Actions, not the sandbox) — it is the only gate standing
   between 30 logged signals and a trade decision.
4. Only after (3): re-read `RANKINGS.md` event-type table and re-tune nothing but the *universe*, keeping the
   gate thresholds frozen at 8-of-10.
