# LIMITATIONS & FLAGGED FOR REVIEW — Kalshi 4.0

**Session:** `arena/e666cf7e-savehumanity`  ·  **Generated:** 2026-12-28T21:11:48Z

## Environment

| Limitation | Consequence | Status |
|---|---|---|
| No outbound egress in this session's sandbox (Kalshi, ESPN, stats.nba.com, api.weather.gov all fail TLS) | All results are computed from **committed** data; no fresh collection happened. Live collection (`kalshi40.live_collect`, scheduled in `kalshi40-live-collect.yml`) and the fee probe are implemented and unit-tested but have not run yet — first dispatch from Actions is pending. | FLAGGED |
| Kalshi demo credentials are not present in the sandbox | No demo order was attempted this session. The existing read-only auth check last passed in Actions (see `data/auth_checks/latest_auth_check.json`). | FLAGGED |
| Fee coefficient 0.07 is taken from the published schedule | If Kalshi changes fees, every ROI in this report shifts. The coefficient is a single constant (`execution.DEFAULT_FEE_RATE`). | VERIFY |

## Data

| Limitation | Consequence |
|---|---|
| 390 resolved markets, 157 of them usable for settlement study | Settlement conclusions rest on a small sample; confidence intervals are wide and are reported rather than hidden |
| 99 labelled markets have **zero quotes** in the archive (S-40-02) | The settlement-sample ceiling is missing live archiving, not builder design: offline variants recover at most ~16 tickers at the cost of the jump window (see DATA_AUDIT). Needs the Actions live cycle |
| Resolution labels cover only Crypto, Weather, NBA, NFL, Other, Perps/Futures categories | No settlement conclusions are possible for most sports or for politics/economics yet |
| Archive span ~73.6 hours | One weekend of behaviour; regime stability is unknown |
| `price_time_snapshots.jsonl` rows have no `ts`; epoch reconstructed from `retrieved_at` | Timestamps are second-accurate but the reconstruction is an assumption, documented here |
| Some books are 0/0 placeholders (no bid, no ask) | Excluded at event build time; a market that never quoted cannot contribute an event |

## Method

| Limitation | Consequence |
|---|---|
| Executable prices assume taker fills at the displayed bid/ask | Real fills can be worse; size is not modelled (a 500-contract order would walk the book) |
| Queue inferred from print volume only (S-40-04); no latency model | Archive quotes carry no book sizes, so queue-ahead is approximated by cumulative volume at/through the posted price. A quote that vanished between snapshots is still credited as tradable for taker strategies |
| Multiple comparisons | Adjusted p-values use Bonferroni over the frozen configuration count, which is conservative but not a substitute for a pre-registered single hypothesis |
| Walk-forward split is time-ordered but single | One split is not a full walk-forward; earlier sessions' concern about regime change is only partly addressed |

## Flagged for review (owner decision needed)

1. **Fee schedule confirmation** — should 0.07 be verified against the current
   published Kalshi fee table before any demo order sizing is trusted?
2. **Maker fee (S-40-01 remainder)** — the fill rule (print at/through the
   posted price) is implemented; the assumed 0.00 maker fee is not. A
   read-only probe is implemented (`kalshi40/demo_probe.py` fees mode +
   `.github/workflows/kalshi40-demo-fee-probe.yml`, manual dispatch: GET
   orders/fills fee aggregates, publishes sanitized totals only) but has
   **not run yet** — it needs the Actions secrets. Until its output lands
   in `research/kalshi40/demo_fee_probe.json`, no passive result may be
   quoted as an edge. Queue position is modelled from print volume only
   (S-40-04; the archive has no book depth), so queue rows are approximate;
   the probe's orderbooks mode is the instrument for measuring real depth.
3. **Repository consolidation** — the repository now contains several parallel
   implementations (`src/`, `savehumanity/`, session folders). Kalshi 4.0 is
   self-contained and does not depend on them, but consolidation is an owner
   decision, not an agent decision, because prior sessions' artefacts are
   evidence.
