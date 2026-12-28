# LIMITATIONS & FLAGGED FOR REVIEW — Kalshi 4.0

**Session:** `arena/e666cf7e-savehumanity`  ·  **Generated:** 2026-12-28T07:29:21Z

## Environment

| Limitation | Consequence | Status |
|---|---|---|
| No outbound egress in this session's sandbox (Kalshi, ESPN, stats.nba.com, api.weather.gov all fail TLS) | All results are computed from **committed** data; no fresh collection happened. Live collection must run in GitHub Actions. | FLAGGED |
| Kalshi demo credentials are not present in the sandbox | No demo order was attempted this session. The existing read-only auth check last passed in Actions (see `data/auth_checks/latest_auth_check.json`). | FLAGGED |
| Fee coefficient 0.07 is taken from the published schedule | If Kalshi changes fees, every ROI in this report shifts. The coefficient is a single constant (`execution.DEFAULT_FEE_RATE`). | VERIFY |

## Data

| Limitation | Consequence |
|---|---|
| 390 resolved markets, 157 of them usable for settlement study | Settlement conclusions rest on a small sample; confidence intervals are wide and are reported rather than hidden |
| Resolution labels cover only Crypto, Weather, NBA, NFL, Other, Perps/Futures categories | No settlement conclusions are possible for most sports or for politics/economics yet |
| Archive span ~73.6 hours | One weekend of behaviour; regime stability is unknown |
| `price_time_snapshots.jsonl` rows have no `ts`; epoch reconstructed from `retrieved_at` | Timestamps are second-accurate but the reconstruction is an assumption, documented here |
| Some books are 0/0 placeholders (no bid, no ask) | Excluded at event build time; a market that never quoted cannot contribute an event |

## Method

| Limitation | Consequence |
|---|---|
| Executable prices assume taker fills at the displayed bid/ask | Real fills can be worse; size is not modelled (a 500-contract order would walk the book) |
| No queue/latency model | A quote that vanished between snapshots is credited as tradable |
| Multiple comparisons | Adjusted p-values use Bonferroni over the frozen configuration count, which is conservative but not a substitute for a pre-registered single hypothesis |
| Walk-forward split is time-ordered but single | One split is not a full walk-forward; earlier sessions' concern about regime change is only partly addressed |

## Flagged for review (owner decision needed)

1. **Fee schedule confirmation** — should 0.07 be verified against the current
   published Kalshi fee table before any demo order sizing is trusted?
2. **Maker-fill modelling (S-40-01)** — requires a documented fill rule; the
   conservative rule (only credit a fill on a print at or through the posted
   price) is proposed but not yet implemented.
3. **Repository consolidation** — the repository now contains several parallel
   implementations (`src/`, `savehumanity/`, session folders). Kalshi 4.0 is
   self-contained and does not depend on them, but consolidation is an owner
   decision, not an agent decision, because prior sessions' artefacts are
   evidence.
