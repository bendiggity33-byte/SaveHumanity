# 10 — Daily parlays (9-of-last-10) & time↔price

## Parlays
- Candidate legs: players who cleared their Kalshi line in **≥9 of their last 10** games
  (`prop_probability.is_9_of_last10`, `cleared_in_last10` always printed).
- Centre/SD are *measured*: SD from last-10 + career season values pooled;
  centre optionally shifted by simulation expected value (minutes/injury adjusted).
- Pricing: Gaussian-copula Monte Carlo with **measured ρ** between legs
  (`measured_correlation` on co-movement in game logs). The **naive product is
  always printed next to the ρ-adjusted price** — withholding the price is not
  allowed; a non-PSD ρ matrix falls back to naive *and is flagged*.
- Parlay stake = 1 unit total (not per leg). STRAT-C preregistration freezes this.

## Time-and-price
- Every collected tick stores: ticker, retrieval time (UTC), `seconds_to_close`,
  yes bid/ask USD, last price USD, volume. REST snapshots every ~5 min in CI
  (`collect-prices.yml`); WS ticks via `kalshi_ws.parse_ws_message` on a long-lived host.
- Analyses per series: corr(seconds-to-close, price), volatility, range, and
  **sharp moves |Δ| ≥ $0.10** between consecutive observations. Each sharp move
  must carry a *verified* news URL or be marked `NEWS_LINK_REQUIRED` — the system
  never invents a headline. Attach: `news_url`, `news_headline`, `news_status=VERIFIED_LINK`.
- Live events are tracked through resolution (`result` field yes/no + status settled);
  the tick files are append-only so the full path to settlement remains auditable.
